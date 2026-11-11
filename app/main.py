from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.database import engine, Base, get_db
from app import models

Base.metadata.create_all(bind=engine)

app = FastAPI(title="SmartAir")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/")
def home():
    return FileResponse("app/templates/index.html")

@app.get("/health")
def health_check():
    return {
        "status": "SmartAir is running"
    }

@app.post("/api/readings")
def create_reading(
    temperature: float,
    humidity: float,
    pressure: float,
    gas_resistance: float,
    tvoc: float,
    formaldehyde: float = None,
    co2: float = None,
    co2_type: int = None,
    db: Session = Depends(get_db)
):

    new_reading = models.SensorReading(
        temperature=temperature,
        humidity=humidity,
        pressure=pressure,
        gas_resistance=gas_resistance,
        tvoc=tvoc,
        formaldehyde=formaldehyde,
        co2=co2,
        co2_type=co2_type
    )

    db.add(new_reading)
    db.commit()
    db.refresh(new_reading)

    return {
        "message": "Reading saved successfully",
        "reading_id": new_reading.id
    }

@app.get("/api/readings")
def get_readings(db: Session = Depends(get_db)):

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
def get_latest_reading(db: Session = Depends(get_db)):

    reading = db.query(models.SensorReading).order_by(
        models.SensorReading.timestamp.desc()
    ).first()

    if reading is None:
        return {
            "message": "No readings available"
        }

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