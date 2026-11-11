from sqlalchemy import Column, Integer, Float, DateTime
from datetime import datetime

from app.database import Base

class SensorReading(Base):

    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True)

    temperature = Column(Float)
    humidity = Column(Float)
    pressure = Column(Float)
    gas_resistance = Column(Float)

    tvoc = Column(Float)
    formaldehyde = Column(Float)

    co2 = Column(Float)
    co2_type = Column(Integer)

    timestamp = Column(DateTime, default=datetime.utcnow)