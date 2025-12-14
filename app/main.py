# app/main.py
from fastapi import FastAPI
from app.routes import flights, bookings, wallet
from app.utils.seed import seed_flights_on_startup

app = FastAPI(title="Flight Booking API (XTechon assignment)")

app.include_router(flights.router, prefix="/flights", tags=["flights"])
app.include_router(bookings.router, prefix="/bookings", tags=["bookings"])
app.include_router(wallet.router, prefix="/wallet", tags=["wallet"])

@app.on_event("startup")
def startup_event():
    # Seed flights and a demo wallet for convenience
    seed_flights_on_startup()
@app.get("/")
def root():
    return {"status": "Flight Booking API running"}

