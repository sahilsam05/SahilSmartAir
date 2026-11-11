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
    eco2: int,
    tvoc: int,
    temperature: float,
    humidity: float,
    db: Session = Depends(get_db)
):

    new_reading = models.SensorReading(
        eco2=eco2,
        tvoc=tvoc,
        temperature=temperature,
        humidity=humidity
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

    readings = db.query(models.SensorReading).all()

    return [
        {
            "id": reading.id,
            "eco2": reading.eco2,
            "tvoc": reading.tvoc,
            "temperature": reading.temperature,
            "humidity": reading.humidity,
            "timestamp": reading.timestamp
        }
        for reading in readings
    ]