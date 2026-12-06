from sqlalchemy import Column, Integer, Float, DateTime, String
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


class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="viewer", nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)