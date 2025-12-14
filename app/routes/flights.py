# app/routes/flights.py
from fastapi import APIRouter, Query, HTTPException
from typing import Optional
from app.database import flights_col
from app.schemas import FlightOut
from bson import ObjectId

router = APIRouter()

def serialize_flight(doc):
    return {
        "flight_id": doc.get("flight_id"),
        "airline": doc.get("airline"),
        "departure_city": doc.get("departure_city"),
        "arrival_city": doc.get("arrival_city"),
        "base_price": doc.get("base_price")
    }

@router.get("/test")
def test():
    return {"status": "flights route working"}

@router.get("/search")
def search_flights(
    departure_city: Optional[str] = Query(None),
    arrival_city: Optional[str] = Query(None)
):
    """
    Returns exactly 10 flights from DB:
      1) fetch up to 10 matching flights
      2) if fewer than 10, add filler flights until count == 10
    """
    query = {}
    if departure_city:
        query["departure_city"] = {"$regex": f"^{departure_city}$", "$options": "i"}
    if arrival_city:
        query["arrival_city"] = {"$regex": f"^{arrival_city}$", "$options": "i"}

    matching = list(flights_col.find(query).limit(10))
    ids = [m["_id"] for m in matching]

    if len(matching) < 10:
        needed = 10 - len(matching)
        fillers = list(flights_col.find({"_id": {"$nin": ids}}).limit(needed))
        result = matching + fillers
    else:
        result = matching

    serialized = [serialize_flight(f) for f in result]
    return {"count": len(serialized), "flights": serialized}
