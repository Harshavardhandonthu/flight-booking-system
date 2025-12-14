from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from datetime import datetime, timedelta
import uuid
import os

from app.database import (
    flights_col,
    bookings_col,
    wallets_col,
    booking_attempts_col
)
from app.schemas import BookingCreate, BookingOut
from app.models import make_booking
from app.utils.pdf_generator import generate_ticket_pdf

router = APIRouter()


def find_flight_by_id(flight_id: str):
    return flights_col.find_one({"flight_id": flight_id})


def generate_pnr():
    return uuid.uuid4().hex[:6].upper()


@router.post("/book", response_model=BookingOut)
def create_booking(payload: BookingCreate):
    # 1. Check flight
    flight = find_flight_by_id(payload.flight_id)
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found")

    # 2. Track booking attempt
    booking_attempts_col.insert_one({
        "flight_id": payload.flight_id,
        "attempt_time": datetime.utcnow()
    })

    # Clean attempts older than 10 minutes (reset logic)
    ten_min_ago = datetime.utcnow() - timedelta(minutes=10)
    booking_attempts_col.delete_many({
        "flight_id": payload.flight_id,
        "attempt_time": {"$lt": ten_min_ago}
    })

    # 3. Dynamic pricing
    base_price = int(flight.get("base_price", 0))
    final_price = base_price

    five_min_ago = datetime.utcnow() - timedelta(minutes=5)
    attempt_count = booking_attempts_col.count_documents({
        "flight_id": payload.flight_id,
        "attempt_time": {"$gte": five_min_ago}
    })

    if attempt_count >= 3:
        final_price = int(base_price * 1.10)

    # 4. Wallet handling
    user_id = payload.user_id
    wallet = wallets_col.find_one({"user_id": user_id})
    if not wallet:
        wallets_col.insert_one({
            "user_id": user_id,
            "balance": 50000,
            "updated_at": datetime.utcnow()
        })
        wallet = wallets_col.find_one({"user_id": user_id})

    if wallet["balance"] < final_price:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient balance. Available ₹{wallet['balance']}, required ₹{final_price}"
        )

    wallets_col.update_one(
        {"user_id": user_id},
        {"$set": {
            "balance": wallet["balance"] - final_price,
            "updated_at": datetime.utcnow()
        }}
    )

    # 5. Create booking
    pnr = generate_pnr()
    booking_doc = make_booking(
        pnr=pnr,
        flight_doc=flight,
        passenger_name=payload.passenger_name,
        final_price=final_price,
        user_id=user_id
    )

    # 6. Generate PDF ticket
    pdf_path = generate_ticket_pdf({
        "pnr": pnr,
        "passenger_name": payload.passenger_name,
        "airline": flight["airline"],
        "flight_id": flight["flight_id"],
        "departure_city": flight["departure_city"],
        "arrival_city": flight["arrival_city"],
        "final_price": final_price,
        "booking_time": booking_doc["booking_time"]
    })

    booking_doc["pdf_path"] = pdf_path
    bookings_col.insert_one(booking_doc)

    return {
        "pnr": pnr,
        "flight_id": flight["flight_id"],
        "passenger_name": payload.passenger_name,
        "final_price": final_price,
        "booking_time": booking_doc["booking_time"].isoformat()
    }


@router.get("/history/{user_id}")
def booking_history(user_id: str):
    rows = bookings_col.find({"user_id": user_id}).sort("booking_time", -1)

    result = []
    for r in rows:
        result.append({
            "pnr": r["pnr"],
            "flight_id": r["flight_id"],
            "airline": r["airline"],
            "route": f"{r['departure_city']} → {r['arrival_city']}",
            "passenger_name": r["passenger_name"],
            "final_price": r["final_price"],
            "booking_time": r["booking_time"].isoformat(),
            "ticket_url": f"/bookings/ticket/{r['pnr']}"
        })

    return {"count": len(result), "bookings": result}


@router.get("/ticket/{pnr}")
def download_ticket(pnr: str):
    booking = bookings_col.find_one({"pnr": pnr})
    if not booking or "pdf_path" not in booking:
        raise HTTPException(status_code=404, detail="Ticket not found")

    path = booking["pdf_path"]
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="PDF file missing")

    return FileResponse(
        path,
        media_type="application/pdf",
        filename=os.path.basename(path)
    )
