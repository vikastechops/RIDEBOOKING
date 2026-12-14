from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, EmailStr, Field
from typing import Literal, Optional
import sqlite3
from passlib.context import CryptContext

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class UserSignupSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)
    role: Literal["passenger", "driver"] = "passenger"
    availability_status: Optional[Literal["available", "unavailable", "offline"]] = "offline"

class UserLoginSchema(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)

class UserResponseSchema(BaseModel):
    user_id: int
    username: str
    email: EmailStr
    role: str
    availability_status: str

def get_db():
    conn = sqlite3.connect("ride_booking.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS User (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('passenger', 'driver')),
            availability_status TEXT NOT NULL DEFAULT 'offline'
        )
    """)
    conn.commit()
    conn.close()

init_db()

@app.get("/", response_class=HTMLResponse)
@app.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/api/signup")
async def api_signup(user: UserSignupSchema):
    password_hash = pwd_context.hash(user.password)
    status = "available" if user.role == "driver" else "offline"

    try:
        conn = get_db()
        cursor = conn.execute(
            """
            INSERT INTO User (username, email, password_hash, role, availability_status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user.username, user.email, password_hash, user.role, status)
        )
        conn.commit()
        new_user_id = cursor.lastrowid
        conn.close()
        return {
            "success": True,
            "message": "Account created successfully!",
            "user_id": new_user_id
        }
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Username or email already exists!")

@app.post("/api/login")
async def api_login(credentials: UserLoginSchema):
    conn = get_db()
    user = conn.execute(
        "SELECT * FROM User WHERE email = ?", (credentials.email,)
    ).fetchone()
    conn.close()

    if not user or not pwd_context.verify(credentials.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password!")

    return {
        "success": True,
        "message": f"Welcome back, {user['username']}!",
        "user": {
            "user_id": user["user_id"],
            "username": user["username"],
            "email": user["email"],
            "role": user["role"],
            "availability_status": user["availability_status"]
        }
    }