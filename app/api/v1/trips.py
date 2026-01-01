from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.trip import Trip

router = APIRouter(prefix="/trips", tags=["trips"])


class TripCreate(BaseModel):
    origin: str = Field(..., max_length=50)
    destination: str = Field(..., max_length=50)
    depart_date: date
    return_date: date | None = None


class TripOut(BaseModel):
    trip_id: int
    origin: str
    destination: str
    depart_date: date
    return_date: date | None = None

    class Config:
        from_attributes = True


@router.post("", response_model=TripOut)
def create_trip(payload: TripCreate, db: Session = Depends(get_db)):
    trip = Trip(
        origin=payload.origin,
        destination=payload.destination,
        depart_date=payload.depart_date,
        return_date=payload.return_date,
    )
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return trip


@router.get("", response_model=list[TripOut])
def list_trips(db: Session = Depends(get_db)):
    return db.query(Trip).order_by(Trip.trip_id.desc()).all()


@router.get("/{trip_id}", response_model=TripOut)
def get_trip(trip_id: int, db: Session = Depends(get_db)):
    trip = db.query(Trip).filter(Trip.trip_id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip


@router.delete("/{trip_id}")
def delete_trip(trip_id: int, db: Session = Depends(get_db)):
    trip = db.query(Trip).filter(Trip.trip_id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    db.delete(trip)
    db.commit()
    return {"deleted": True, "trip_id": trip_id}
