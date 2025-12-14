# app/schemas.py
from pydantic import BaseModel, Field
from typing import Optional

class FlightOut(BaseModel):
    flight_id: str
    airline: str
    departure_city: str
    arrival_city: str
    base_price: int

class FlightSearchParams(BaseModel):
    departure_city: Optional[str] = None
    arrival_city: Optional[str] = None

class BookingCreate(BaseModel):
    flight_id: str
    passenger_name: str
    user_id: str = Field(..., description="Simple user identifier for wallet ownership")

class BookingOut(BaseModel):
    pnr: str
    flight_id: str
    passenger_name: str
    final_price: int
    booking_time: str

class WalletOut(BaseModel):
    user_id: str
    balance: int
