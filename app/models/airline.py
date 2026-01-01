from sqlalchemy import Column, String, DateTime
from sqlalchemy.sql import func
from app.core.database import Base

class AirlineCode(Base):
    __tablename__ = "airline_codes"

    # IATA code is typically 2 chars (e.g., F9), ICAO is 3 (optional use)
    code = Column(String(3), primary_key=True)
    name = Column(String(200), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
