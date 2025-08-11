from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from pydantic import BaseModel
from typing import Optional

router = APIRouter()
security = HTTPBearer()

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600

class UserProfile(BaseModel):
    id: str
    username: str
    email: str
    role: str
    permissions: list[str]

@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    """Authenticate user and return access token"""
    # TODO: Implement actual authentication logic
    if request.username == "demo" and request.password == "demo":
        return TokenResponse(
            access_token="demo_token_12345",
            token_type="bearer",
            expires_in=3600
        )
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials"
    )

@router.get("/profile", response_model=UserProfile)
async def get_profile(token: str = Depends(security)):
    """Get current user profile"""
    # TODO: Implement token validation and user lookup
    return UserProfile(
        id="user_123",
        username="demo",
        email="demo@example.com",
        role="agent",
        permissions=["read_interactions", "create_interactions"]
    )

@router.post("/logout")
async def logout(token: str = Depends(security)):
    """Logout user and invalidate token"""
    # TODO: Implement token invalidation
    return {"message": "Successfully logged out"}