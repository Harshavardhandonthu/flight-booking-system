# app/database.py
# Simple MongoDB connection helper (PyMongo).
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "flight_app")

client = MongoClient(MONGO_URI)
db = client[DB_NAME]

# Collections
flights_col = db["flights"]
bookings_col = db["bookings"]
wallets_col = db["wallets"]
booking_attempts_col = db["booking_attempts"]



