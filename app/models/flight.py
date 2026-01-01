from sqlalchemy import Column, Integer, String, DECIMAL, DateTime, ForeignKey
from sqlalchemy.sql import func



from app.core.database import Base


class FlightSource(Base):
    __tablename__ = "flight_sources"

    source_id = Column(Integer, primary_key=True, autoincrement=True)
    source_name = Column(String(100), nullable=False)
    source_url = Column(String(255), nullable=False)


class FlightPrice(Base):
    __tablename__ = "flight_prices"

    price_id = Column(Integer, primary_key=True, autoincrement=True)
    trip_id = Column(Integer, ForeignKey("trips.trip_id", ondelete="CASCADE"), nullable=False)
    source_id = Column(Integer, ForeignKey("flight_sources.source_id", ondelete="CASCADE"), nullable=False)

    airline = Column(String(100), nullable=True)
    price = Column(DECIMAL(10, 2), nullable=False)
    retrieved_at = Column(DateTime, server_default=func.now())
