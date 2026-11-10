from sqlalchemy import Column, Integer, Float, DateTime
from datetime import datetime

from app.database import Base

class SensorReading(Base):

    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True)

    eco2 = Column(Integer)
    tvoc = Column(Integer)

    temperature = Column(Float)
    humidity = Column(Float)

    timestamp = Column(DateTime, default=datetime.utcnow)