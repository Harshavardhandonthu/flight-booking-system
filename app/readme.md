# Flight Booking System

Tech Stack:
- Backend: FastAPI (Python)
- Database: MongoDB (Local)
- PDF: ReportLab

Features:
- Database-driven flight search (10 results)
- Dynamic surge pricing (3 attempts / 5 min → +10%)
- Wallet system (₹50,000 default)
- PDF ticket generation & re-download
- Booking history with PNR

Run:
1. Activate venv
2. Start MongoDB
3. python -m uvicorn app.main:app --reload
