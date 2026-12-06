import os
import asyncio
import re
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, Request, Form, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from starlette.middleware.sessions import SessionMiddleware
from dotenv import load_dotenv
from pwdlib import PasswordHash

from app.database import engine, Base, get_db, SessionLocal
from app import models
from app.air_quality import CO2_TYPE_ESTIMATED, assess_air_quality

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH")
SESSION_COOKIE_SECURE = os.getenv(
    "SESSION_COOKIE_SECURE", "false"
).lower() == "true"

RUN_SENSOR_COLLECTOR = os.getenv(
    "RUN_SENSOR_COLLECTOR", "true"
).lower() == "true"

if not SECRET_KEY or not ADMIN_USERNAME or not ADMIN_PASSWORD_HASH:
    raise ValueError("Missing login settings in .env file")

password_hash = PasswordHash.recommended()

Base.metadata.create_all(bind=engine)


async def collect_sensor_readings():
    from app.sensor.bme680 import BME680Sensor
    from app.sensor.tvoc import TVOCSensor
    from app.mqtt_publisher import publish_reading

    bme_sensor = None
    tvoc_sensor = None

    while True:
        db = None

        try:
            if bme_sensor is None:
                bme_sensor = await asyncio.to_thread(BME680Sensor)

            if tvoc_sensor is None:
                tvoc_sensor = await asyncio.to_thread(TVOCSensor)

            bme_reading = await asyncio.to_thread(
                bme_sensor.read_sensor
            )

            tvoc_reading = await asyncio.to_thread(
                tvoc_sensor.read_sensor
            )

            db = SessionLocal()

            new_reading = models.SensorReading(
                temperature=bme_reading["temperature"],
                humidity=bme_reading["humidity"],
                pressure=bme_reading["pressure"],
                gas_resistance=bme_reading["gas_resistance"],
                tvoc=tvoc_reading["tvoc"],
                formaldehyde=tvoc_reading["formaldehyde"],
                co2=tvoc_reading["co2"],
                co2_type=CO2_TYPE_ESTIMATED
            )

            db.add(new_reading)
            db.commit()

            aws_reading = {
                "device": "SmartAir-RaspberryPi",
                "temperature": new_reading.temperature,
                "humidity": new_reading.humidity,
                "pressure": new_reading.pressure,
                "gas_resistance": new_reading.gas_resistance,
                "tvoc": new_reading.tvoc,
                "formaldehyde": new_reading.formaldehyde,
                "co2": new_reading.co2,
                "co2_type": "estimated",
                "timestamp": new_reading.timestamp.isoformat()
            }

            try:
                await asyncio.to_thread(
                    publish_reading, aws_reading
                )
            except Exception as mqtt_error:
                print("AWS publishing error:", mqtt_error)

            print("SmartAir readings saved:")
            print("BME680:", bme_reading)
            print("TVOC:", tvoc_reading)

        except Exception as error:
            print("Sensor reading error:", error)

            if bme_sensor is not None:
                try:
                    await asyncio.to_thread(bme_sensor.close)
                except Exception:
                    pass

            if tvoc_sensor is not None:
                try:
                    await asyncio.to_thread(tvoc_sensor.close)
                except Exception:
                    pass

            bme_sensor = None
            tvoc_sensor = None

        finally:
            if db is not None:
                db.close()

        await asyncio.sleep(10)


@asynccontextmanager
async def lifespan(app: FastAPI):
    sensor_task = None

    if RUN_SENSOR_COLLECTOR:
        print("Starting Raspberry Pi sensor collector")
        sensor_task = asyncio.create_task(
            collect_sensor_readings()
        )
    else:
        print("Starting AWS MQTT cloud subscriber")

        from app.mqtt_subscriber import start_subscriber

        await asyncio.to_thread(start_subscriber)

    try:
        yield

    finally:
        if sensor_task is not None:
            sensor_task.cancel()

            try:
                await sensor_task
            except asyncio.CancelledError:
                pass

            from app.mqtt_publisher import disconnect_mqtt

            disconnect_mqtt()

        else:
            from app.mqtt_subscriber import stop_subscriber

            await asyncio.to_thread(stop_subscriber)


app = FastAPI(
    title="SmartAir",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
    lifespan=lifespan
)

app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    session_cookie="smartair_session",
    max_age=3600,
    same_site="lax",
    https_only=SESSION_COOKIE_SECURE
)

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)


class SensorReadingCreate(BaseModel):
    temperature: float
    humidity: float
    pressure: float
    gas_resistance: float
    tvoc: float | None = None
    formaldehyde: float | None = None
    co2: float | None = None
    co2_type: int | None = None


def require_user(request: Request):
    if not request.session.get("user_id") and not request.session.get(
        "admin_logged_in"
    ):
        raise HTTPException(
            status_code=401,
            detail="Login required"
        )


def require_admin(request: Request):
    if not request.session.get("admin_logged_in"):
        raise HTTPException(
            status_code=403,
            detail="Administrator access required"
        )


@app.get("/login")
def login_page():
    return FileResponse("app/templates/login.html")


@app.get("/register")
def register_page():
    return FileResponse("app/templates/register.html")


@app.post("/register")
def register(
    username: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db)
):
    username = username.strip()

    if not re.fullmatch(r"[a-zA-Z0-9_.-]{3,50}", username):
        raise HTTPException(
            status_code=400,
            detail="Username must be 3-50 characters and use only letters, numbers, dots, underscores or hyphens."
        )

    if len(password) < 12 or len(password) > 128:
        raise HTTPException(
            status_code=400,
            detail="Password must be between 12 and 128 characters."
        )

    if password != confirm_password:
        raise HTTPException(
            status_code=400,
            detail="Passwords do not match."
        )

    existing_user = db.query(models.User).filter(
        models.User.username == username
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username is unavailable."
        )

    new_user = models.User(
        username=username,
        password_hash=password_hash.hash(password),
        role="viewer"
    )

    db.add(new_user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Username is unavailable."
        )

    return RedirectResponse(
        "/login",
        status_code=303
    )


@app.post("/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    if username == ADMIN_USERNAME:
        if password_hash.verify(password, ADMIN_PASSWORD_HASH):
            request.session.clear()
            request.session["admin_logged_in"] = True
            return RedirectResponse("/", status_code=303)

    user = db.query(models.User).filter(
        models.User.username == username.strip()
    ).first()

    if user and password_hash.verify(
        password, user.password_hash
    ):
        request.session.clear()
        request.session["user_id"] = user.id
        request.session["username"] = user.username
        request.session["role"] = user.role

        return RedirectResponse("/", status_code=303)

    return FileResponse(
        "app/templates/login.html",
        status_code=401
    )


@app.post("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)


@app.get("/")
def home(request: Request):
    if not request.session.get("user_id") and not request.session.get(
        "admin_logged_in"
    ):
        return RedirectResponse("/login")

    return FileResponse("app/templates/index.html")


@app.get("/health")
def health_check(user: None = Depends(require_user)):
    return {"status": "SmartAir is running"}


@app.post("/api/readings")
def create_reading(
    reading: SensorReadingCreate,
    db: Session = Depends(get_db),
    admin: None = Depends(require_admin)
):
    new_reading = models.SensorReading(
        temperature=reading.temperature,
        humidity=reading.humidity,
        pressure=reading.pressure,
        gas_resistance=reading.gas_resistance,
        tvoc=reading.tvoc,
        formaldehyde=reading.formaldehyde,
        co2=reading.co2,
        co2_type=reading.co2_type
    )

    db.add(new_reading)
    db.commit()
    db.refresh(new_reading)

    return {
        "message": "Reading saved successfully",
        "reading_id": new_reading.id
    }


@app.get("/api/readings")
def get_readings(
    db: Session = Depends(get_db),
    user: None = Depends(require_user)
):
    readings = db.query(models.SensorReading).order_by(
        models.SensorReading.timestamp.desc()
    ).all()

    return [
        {
            "id": reading.id,
            "temperature": reading.temperature,
            "humidity": reading.humidity,
            "pressure": reading.pressure,
            "gas_resistance": reading.gas_resistance,
            "tvoc": reading.tvoc,
            "formaldehyde": reading.formaldehyde,
            "co2": reading.co2,
            "co2_type": reading.co2_type,
            "timestamp": reading.timestamp
        }
        for reading in readings
    ]


@app.get("/api/readings/latest")
def get_latest_reading(
    db: Session = Depends(get_db),
    user: None = Depends(require_user)
):
    reading = db.query(models.SensorReading).order_by(
        models.SensorReading.timestamp.desc()
    ).first()

    if reading is None:
        return {"message": "No readings available"}

    return {
        "id": reading.id,
        "temperature": reading.temperature,
        "humidity": reading.humidity,
        "pressure": reading.pressure,
        "gas_resistance": reading.gas_resistance,
        "tvoc": reading.tvoc,
        "formaldehyde": reading.formaldehyde,
        "co2": reading.co2,
        "co2_type": reading.co2_type,
        "timestamp": reading.timestamp
    }


@app.get("/api/air-quality")
def get_air_quality_assessment(
    db: Session = Depends(get_db),
    user: None = Depends(require_user)
):
    readings = db.query(models.SensorReading).order_by(
        models.SensorReading.timestamp.desc()
    ).limit(60).all()

    def as_dict(reading):
        return {
            "temperature": reading.temperature,
            "humidity": reading.humidity,
            "pressure": reading.pressure,
            "gas_resistance": reading.gas_resistance,
            "tvoc": reading.tvoc,
            "formaldehyde": reading.formaldehyde,
            "co2": reading.co2,
            "co2_type": reading.co2_type,
        }

    current = as_dict(readings[0]) if readings else {
        "temperature": None,
        "humidity": None,
        "pressure": None,
        "gas_resistance": None,
        "tvoc": None,
        "formaldehyde": None,
        "co2": None,
        "co2_type": None,
    }

    assessment = assess_air_quality(
        current,
        [as_dict(item) for item in readings]
    )

    assessment["timestamp"] = (
        readings[0].timestamp if readings else None
    )

    return assessment