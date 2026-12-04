from app.database import Base, engine, SessionLocal
from app.models import SensorReading
from app.sensor.bme680 import BME680Sensor

Base.metadata.create_all(bind=engine)

sensor = BME680Sensor()
reading = sensor.read_sensor()

db = SessionLocal()

try:
    new_reading = SensorReading(
        temperature=reading["temperature"],
        humidity=reading["humidity"],
        pressure=reading["pressure"],
        gas_resistance=reading["gas_resistance"],
        tvoc=None,
        formaldehyde=None,
        co2=None,
        co2_type=None
    )

    db.add(new_reading)
    db.commit()

    print("Reading saved successfully!")
    print(reading)

finally:
    db.close()