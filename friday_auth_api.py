from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from supabase import create_client
from dotenv import load_dotenv
import os
from jose import jwt, JWTError
from passlib.context import CryptContext
from datetime import datetime, timedelta

load_dotenv()

app = FastAPI()
security = HTTPBearer()

# Supabase connection
supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_KEY")
)

# JWT settings
SECRET_KEY = "your-secret-key-change-this-in-production"  # Change this!
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Models
class User(BaseModel):
    email: str
    password: str

class Note(BaseModel):
    title: str
    content: str

# Helper functions
# SIMPLE VERSION (for learning only!)
def hash_password(password: str):
    return password + "_hashed"  # Not secure, just for learning!

def verify_password(plain_password: str, hashed_password: str):
    return plain_password + "_hashed" == hashed_password

def create_token(email: str):
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    data = {"sub": email, "exp": expire}
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if email is None:
            raise HTTPException(401, "Invalid token")
        return email
    except JWTError:
        raise HTTPException(401, "Invalid token")

# Auth endpoints
@app.post("/register")
def register(user: User):
    # Check if user exists
    existing = supabase.table("users").select("*").eq("email", user.email).execute()
    if existing.data:
        raise HTTPException(400, "User already exists")
    
    # Create user
    hashed_pw = hash_password(user.password)
    result = supabase.table("users").insert({
        "email": user.email,
        "password": hashed_pw
    }).execute()
    
    return {"message": "User registered successfully", "email": user.email}

@app.post("/login")
def login(user: User):
    # Find user
    result = supabase.table("users").select("*").eq("email", user.email).execute()
    
    if not result.data:
        raise HTTPException(401, "Invalid credentials")
    
    db_user = result.data[0]
    
    # Verify password
    if not verify_password(user.password, db_user["password"]):
        raise HTTPException(401, "Invalid credentials")
    
    # Create token
    token = create_token(user.email)
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "email": user.email
    }

# Protected notes endpoints
@app.get("/")
def home():
    return {"message": "Auth API - Use /register or /login"}

@app.post("/notes")
def create_note(note: Note, email: str = Depends(verify_token)):
    result = supabase.table("notes").insert({
        "title": note.title,
        "content": note.content,
        "user_email": email  # Link note to user!
    }).execute()
    return {"note": result.data[0]}

@app.get("/notes")
def get_notes(email: str = Depends(verify_token)):
    # Only get notes for logged-in user
    result = supabase.table("notes").select("*").eq("user_email", email).execute()
    return {"notes": result.data}

@app.get("/notes/{note_id}")
def get_note(note_id: int, email: str = Depends(verify_token)):
    result = supabase.table("notes").select("*").eq("id", note_id).eq("user_email", email).execute()
    if not result.data:
        raise HTTPException(404, "Note not found")
    return {"note": result.data[0]}

@app.put("/notes/{note_id}")
def update_note(note_id: int, note: Note, email: str = Depends(verify_token)):
    result = supabase.table("notes").update({
        "title": note.title,
        "content": note.content
    }).eq("id", note_id).eq("user_email", email).execute()
    
    if not result.data:
        raise HTTPException(404, "Note not found")
    return {"note": result.data[0]}

@app.delete("/notes/{note_id}")
def delete_note(note_id: int, email: str = Depends(verify_token)):
    result = supabase.table("notes").delete().eq("id", note_id).eq("user_email", email).execute()
    if not result.data:
        raise HTTPException(404, "Note not found")
    return {"message": "Note deleted"}