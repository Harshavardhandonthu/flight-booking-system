# app/utils/seed.py
# Seeds flights (12) into flights collection if empty, and creates a demo wallet for 'user1'
from datetime import datetime
from random import choice, randint
from app.database import flights_col, wallets_col
import os
from app.models import make_flight, make_wallet

AIRLINES = [
    "Indigo", "Air India", "SpiceJet", "Vistara",
    "GoAir", "AirAsia", "Akasa Air", "TruJet"
]
CITIES = [
    "Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Chennai",
    "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Lucknow"
]

def generate_flight_id(i: int) -> str:
    return f"XT{2025}{i:03d}"

def seed_flights_on_startup():
    # Seed flights if empty
    if flights_col.count_documents({}) == 0:
        flights = []
        used_pairs = set()
        i = 1
        while len(flights) < 12:
            dep = choice(CITIES)
            arr = choice(CITIES)
            if dep == arr:
                continue
            pair = (dep, arr)
            if pair in used_pairs:
                continue
            used_pairs.add(pair)
            flight = make_flight(
                flight_id=generate_flight_id(i),
                airline=choice(AIRLINES),
                departure_city=dep,
                arrival_city=arr,
                base_price=randint(2000, 3000)
            )
            flights.append(flight)
            i += 1
        flights_col.insert_many(flights)
        print(f"Seeded {len(flights)} flights.")

    # Create a demo wallet for 'user1' if not exists
    demo_user = "user1"
    if wallets_col.find_one({"user_id": demo_user}) is None:
        default_balance = int(os.getenv("DEFAULT_WALLET_BALANCE", 50000))
        wallets_col.insert_one(make_wallet(user_id=demo_user, balance=default_balance))
        print(f"Created demo wallet for user '{demo_user}' with balance ₹{default_balance}.")
