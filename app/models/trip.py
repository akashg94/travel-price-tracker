from sqlalchemy import Column, Integer, String, Date, DateTime
from sqlalchemy.sql import func
from app.core.database import Base

class Trip(Base):
    __tablename__ = "trips"
    
    trip_id = Column(Integer, primary_key=True, autoincrement=True)
    origin = Column(String(50), nullable=False)
    destination = Column(String(50), nullable=False)
    depart_date = Column(Date, nullable=False)
    return_date = Column(Date, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
