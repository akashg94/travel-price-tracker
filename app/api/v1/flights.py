from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import asc, desc

from app.core.database import get_db
from app.models.trip import Trip
from app.models.flight import FlightSource, FlightPrice
from app.services.amadeus_service import AmadeusClient

router = APIRouter(prefix="/flights", tags=["flights"])


# -------------------------
# Request Models
# -------------------------
class FlightPriceCreate(BaseModel):
    trip_id: int
    source_id: int
    airline: str | None = Field(default=None, max_length=100)
    price: float = Field(..., gt=0)


class FlightSearchRequest(BaseModel):
    origin: str = Field(..., max_length=50)
    destination: str = Field(..., max_length=50)
    depart_date: date
    return_date: date | None = None
    force_refresh: bool = False


# -------------------------
# Routes
# -------------------------
@router.get("/sources")
def list_sources(db: Session = Depends(get_db)):
    return db.query(FlightSource).order_by(FlightSource.source_id.asc()).all()


@router.get("/trip/{trip_id}")
def list_prices_for_trip(trip_id: int, db: Session = Depends(get_db)):
    trip = db.query(Trip).filter(Trip.trip_id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    prices = (
        db.query(FlightPrice)
        .filter(FlightPrice.trip_id == trip_id)
        .order_by(desc(FlightPrice.retrieved_at))
        .all()
    )
    return {"trip_id": trip_id, "prices": prices}


@router.post("/prices")
def insert_price(payload: FlightPriceCreate, db: Session = Depends(get_db)):
    trip = db.query(Trip).filter(Trip.trip_id == payload.trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    source = db.query(FlightSource).filter(FlightSource.source_id == payload.source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Flight source not found")

    row = FlightPrice(
        trip_id=payload.trip_id,
        source_id=payload.source_id,
        airline=payload.airline,
        price=Decimal(str(payload.price)),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.post("/search")
def search_flights(payload: FlightSearchRequest, db: Session = Depends(get_db)):
    """
    Amadeus search:
    - creates a trip
    - calls Amadeus flight offers search
    - stores top 3 offers as price snapshots
    - returns prices + cheapest
    """

    # 1) Create Trip
    trip = Trip(
        origin=payload.origin,
        destination=payload.destination,
        depart_date=payload.depart_date,
        return_date=payload.return_date,
    )
    db.add(trip)
    db.commit()
    db.refresh(trip)
    trip_id = trip.trip_id

    # 2) Ensure we have an "Amadeus" source row
    source = db.query(FlightSource).filter(FlightSource.source_name == "Amadeus").first()
    if not source:
        source = FlightSource(source_name="Amadeus", source_url="https://developers.amadeus.com")
        db.add(source)
        db.commit()
        db.refresh(source)
    AMADEUS_SOURCE_ID = source.source_id

    # 3) Call Amadeus
    amadeus = AmadeusClient()
    data = amadeus.flight_offers_search(
        origin=payload.origin,
        destination=payload.destination,
        depart_date=str(payload.depart_date),
        return_date=str(payload.return_date) if payload.return_date else None,
        adults=1,
        max_results=10,
    )

    offers = data.get("data", []) or []
    if not offers:
        return {
            "trip_id": trip_id,
            "origin": payload.origin,
            "destination": payload.destination,
            "depart_date": payload.depart_date,
            "return_date": payload.return_date,
            "inserted_offers": 0,
            "prices": [],
            "cheapest": None,
            "source": "Amadeus API",
            "note": "No offers returned from Amadeus (test env can be limited).",
        }

    # 4) Optional: lookup airline names (if your amadeus_service has it)
    airline_codes = []
    for offer in offers:
        airline_codes.extend(offer.get("validatingAirlineCodes") or [])

    airline_map = {}
    if hasattr(amadeus, "airline_code_lookup"):
        try:
            airline_map = amadeus.airline_code_lookup(sorted(set(airline_codes)))
        except Exception:
            airline_map = {}

    # 5) Store top 3 offers only (keeps DB clean)
    inserted = 0
    for offer in offers[:3]:
        total = float(offer["price"]["total"])
        codes = offer.get("validatingAirlineCodes") or []
        code = codes[0] if codes else None

        airline = airline_map.get(code) if code else None
        if not airline:
            airline = code  # fallback to code like "F9"

        db.add(
            FlightPrice(
                trip_id=trip_id,
                source_id=AMADEUS_SOURCE_ID,
                airline=airline,
                price=Decimal(str(total)),
            )
        )
        inserted += 1

    db.commit()

    # 6) Return cheapest
    prices = (
        db.query(FlightPrice)
        .filter(FlightPrice.trip_id == trip_id)
        .order_by(asc(FlightPrice.price))
        .all()
    )
    cheapest = prices[0] if prices else None

    return {
        "trip_id": trip_id,
        "origin": payload.origin,
        "destination": payload.destination,
        "depart_date": payload.depart_date,
        "return_date": payload.return_date,
        "inserted_offers": inserted,
        "prices": prices,
        "cheapest": cheapest,
        "source": "Amadeus API",
    }


@router.get("/cheapest/{trip_id}")
def cheapest_flight(trip_id: int, db: Session = Depends(get_db)):
    trip = db.query(Trip).filter(Trip.trip_id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    cheapest = (
        db.query(FlightPrice)
        .filter(FlightPrice.trip_id == trip_id)
        .order_by(asc(FlightPrice.price))
        .first()
    )

    if not cheapest:
        return {"trip_id": trip_id, "cheapest": None, "message": "No flight prices stored yet"}

    return {"trip_id": trip_id, "cheapest": cheapest}
