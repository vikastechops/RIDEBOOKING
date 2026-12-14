from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, EmailStr, Field
from typing import Literal, Optional
from passlib.context import CryptContext
import mysql.connector
from database import get_db_connection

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
@app.get("/", response_class=HTMLResponse)
@app.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    return templates.TemplateResponse(request=request, name="signup.html")

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

@app.post("/api/signup")
async def api_signup(user: UserSignupSchema):
    conn = get_db_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="Database connection failed!")

    cursor = conn.cursor(dictionary=True)
    password_hash = pwd_context.hash(user.password)
    status = "available" if user.role == "driver" else "offline"

    try:
        cursor.execute(
            """
            INSERT INTO User (username, email, password_hash, role, availability_status)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (user.username, user.email, password_hash, user.role, status)
        )
        conn.commit()
        new_user_id = cursor.lastrowid
        return {
            "success": True,
            "message": "Account created successfully!",
            "user_id": new_user_id
        }
    except mysql.connector.IntegrityError:
        raise HTTPException(status_code=400, detail="Username or email already exists!")
    finally:
        cursor.close()
        conn.close()

@app.post("/api/login")
async def api_login(credentials: UserLoginSchema):
    conn = get_db_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="Database connection failed!")

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM User WHERE email = %s", (credentials.email,)
        )
        user = cursor.fetchone()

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
    finally:
        cursor.close()
        conn.close()