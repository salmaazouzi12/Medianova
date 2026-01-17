from datetime import datetime, timedelta
from typing import Optional
import uuid
import json

from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status, Body, Response, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.app.db import get_db
from backend.app.models import User
from fastapi import APIRouter

# ============================================
# Router setup
# ============================================
router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)

# ============================================
# Pydantic Models
# ============================================
class UserCreate(BaseModel):
    email: str
    username: str
    password: str
    full_name: str | None = None

class UserLogin(BaseModel):
    email: str
    password: str

# ============================================
# JWT & Security Config
# ============================================
SECRET_KEY = "1abb877ba8126cec5cdc0c46c4fa6e4f4063b6d392b681a3b308729229f60793"  # Change this in production!
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Use bcrypt_sha256 to support long passwords
pwd_context = CryptContext(schemes=["bcrypt_sha256"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# ============================================
# Password utilities
# ============================================
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash a password safely"""
    return pwd_context.hash(password)

# ============================================
# JWT token utilities
# ============================================
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT token for the user"""
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Get the currently logged-in user from the token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
    return user

# ============================================
# OPTIONS Handlers for CORS Preflight
# ============================================
@router.options("/login")
@router.options("/register")
@router.options("/me")
async def auth_options(request: Request):
    """Handle CORS preflight requests for auth endpoints"""
    origin = request.headers.get("origin", "http://localhost:5173")
    allowed_origins = ["http://localhost:5173", "http://localhost:3000", "http://localhost:8080"]
    
    if origin not in allowed_origins:
        origin = allowed_origins[0] if allowed_origins else "*"
    
    return Response(
        status_code=200,
        headers={
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Methods": "POST, GET, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type, Authorization",
            "Access-Control-Allow-Credentials": "true",
            "Access-Control-Max-Age": "86400",
        }
    )

# ============================================
# AUTH ENDPOINTS
# ============================================
@router.post("/register")
async def register(
    user_create: UserCreate = Body(...),
    db: Session = Depends(get_db)
):
    """Register a new user"""
    # Check if user exists
    if db.query(User).filter(User.email == user_create.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    if db.query(User).filter(User.username == user_create.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    
    # Create user
    user = User(
        id=str(uuid.uuid4()),
        email=user_create.email,
        username=user_create.username,
        hashed_password=get_password_hash(user_create.password),
        full_name=user_create.full_name
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Create token
    access_token = create_access_token(data={"sub": user.email})
    
    # Return JSON response (not Response object with dict)
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "email": user.email,
            "username": user.username,
            "full_name": user.full_name
        }
    }

@router.post("/login")
async def login(
    credentials: UserLogin = Body(...),
    db: Session = Depends(get_db)
):
    """Login an existing user"""
    # Find user
    user = db.query(User).filter(User.email == credentials.email).first()
    
    # Verify password
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Create token
    access_token = create_access_token(data={"sub": user.email})
    
    # Return JSON response
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "email": user.email,
            "username": user.username,
            "full_name": user.full_name
        }
    }

@router.get("/me")
async def get_me(
    current_user: User = Depends(get_current_user)
):
    """Get current logged-in user"""
    # Return JSON response
    return {
        "email": current_user.email,
        "username": current_user.username,
        "full_name": current_user.full_name,
        "is_admin": current_user.is_admin
    }