# app/routes/wallet.py
from fastapi import APIRouter, HTTPException
from app.database import wallets_col
from app.models import make_wallet
from datetime import datetime
import os

router = APIRouter()

DEFAULT_BALANCE = int(os.getenv("DEFAULT_WALLET_BALANCE", 50000))

@router.post("/init/{user_id}")
def init_wallet(user_id: str):
    existing = wallets_col.find_one({"user_id": user_id})
    if existing:
        return {"message": "Wallet already exists", "wallet": {"user_id": user_id, "balance": existing.get("balance")}}

    doc = make_wallet(user_id=user_id, balance=DEFAULT_BALANCE)
    wallets_col.insert_one(doc)
    return {"message": "Wallet created", "wallet": {"user_id": user_id, "balance": DEFAULT_BALANCE}}

@router.get("/{user_id}")
def get_wallet(user_id: str):
    w = wallets_col.find_one({"user_id": user_id})
    if not w:
        raise HTTPException(status_code=404, detail="Wallet not found")
    return {"user_id": w.get("user_id"), "balance": w.get("balance"), "updated_at": w.get("updated_at").isoformat() if hasattr(w.get("updated_at"), "isoformat") else str(w.get("updated_at"))}
