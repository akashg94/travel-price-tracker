from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.config import get_settings

router = APIRouter(prefix="/system", tags=["system"])
settings = get_settings()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/db-check")
def db_check(db: Session = Depends(get_db)):
    row = db.execute(text("SELECT 1")).fetchone()
    return {"db": "ok", "result": int(row[0]) if row else None}


@router.post("/cleanup")
def cleanup(db: Session = Depends(get_db)):
    days = getattr(settings, "PRICE_RETENTION_DAYS", 7)

    flight_deleted = db.execute(
        text("DELETE FROM flight_prices WHERE retrieved_at < NOW() - INTERVAL :days DAY"),
        {"days": days},
    ).rowcount

    hotel_deleted = db.execute(
        text("DELETE FROM hotel_prices WHERE retrieved_at < NOW() - INTERVAL :days DAY"),
        {"days": days},
    ).rowcount

    db.commit()
    return {
        "retention_days": days,
        "deleted": {"flight_prices": flight_deleted, "hotel_prices": hotel_deleted},
    }
