"""
Authentication module using Better Auth concepts
Since Better Auth is typically a frontend-focused library, we'll implement a basic
JWT-based authentication system that works with our FastAPI backend.
"""
from datetime import datetime, timedelta
from typing import Optional
import jwt
from fastapi import HTTPException, Header
from .config.settings import settings


# Secret key for JWT encoding/decoding
SECRET_KEY = settings.better_auth_secret or "fallback-secret-key-for-development"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str = Header(...)):
    """Verify the JWT token from the Authorization header."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Could not validate credentials")
        return user_id
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")


# Example of how to use the auth in a route:
# 
# from fastapi import Depends
#
# @app.get("/protected-route")
# async def protected_route(user_id: str = Depends(verify_token)):
#     return {"message": f"Hello {user_id}, you are authenticated!"}