from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from database.connection import engine
from backend.schemas.data_schema import Credentials
from backend.services.auth_service import hash_pw, verify_pw, make_token
router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register")
def register(c: Credentials):
    with engine.begin() as con:
        if con.execute(text("SELECT 1 FROM users WHERE username=:u"), {"u": c.username}).first(): raise HTTPException(409, "Username taken")
        r = con.execute(text("INSERT INTO users (username, password_hash) VALUES (:u,:h)"), {"u": c.username, "h": hash_pw(c.password)})
    return {"token": make_token(r.lastrowid), "username": c.username}

@router.post("/login")
def login(c: Credentials):
    with engine.connect() as con:
        row = con.execute(text("SELECT id, password_hash FROM users WHERE username=:u"), {"u": c.username}).first()
    if not row or not verify_pw(c.password, row[1]): raise HTTPException(401, "Wrong username or password")
    return {"token": make_token(row[0]), "username": c.username}
