from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from fastapi.middleware.cors import CORSMiddleware
import json
from pathlib import Path
from datetime import datetime
import os

app = FastAPI(title="Portfolio Backend")

# allow frontend dev origin
FRONTEND_ORIGINS = [os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = Path("messages.json")

class ContactIn(BaseModel):
    name: str
    email: EmailStr
    message: str

@app.get("/ping")
def ping():
    return {"ok": True}

@app.post("/contact")
def receive_contact(payload: ContactIn):
    entry = {
        "name": payload.name,
        "email": payload.email,
        "message": payload.message,
        "received_at": datetime.utcnow().isoformat() + "Z"
    }
    # ensure file exists
    if not DATA_FILE.exists():
        DATA_FILE.write_text("[]", encoding="utf-8")
    # load, append, save
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        data.append(entry)
        DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not save message: {e}")
    return {"status": "ok", "message": "Message received"}
