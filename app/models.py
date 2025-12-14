# app/models.py
# Lightweight "models" file that documents the fields we store.
# We use PyMongo directly; these are helpers / constants rather than ORM models.

from datetime import datetime

def make_flight(flight_id: str, airline: str, departure_city: str, arrival_city: str, base_price: int):
    return {
        "flight_id": flight_id,
        "airline": airline,
        "departure_city": departure_city,
        "arrival_city": arrival_city,
        "base_price": base_price,
        "seeded_at": datetime.utcnow()
    }

def make_booking(pnr: str, flight_doc: dict, passenger_name: str, final_price: int, user_id: str):
    return {
        "pnr": pnr,
        "flight_id": flight_doc.get("flight_id"),
        "airline": flight_doc.get("airline"),
        "departure_city": flight_doc.get("departure_city"),
        "arrival_city": flight_doc.get("arrival_city"),
        "passenger_name": passenger_name,
        "final_price": final_price,
        "booking_time": datetime.utcnow(),
        "user_id": user_id
    }

def make_wallet(user_id: str, balance: int):
    return {
        "user_id": user_id,
        "balance": balance,
        "updated_at": datetime.utcnow()
    }
