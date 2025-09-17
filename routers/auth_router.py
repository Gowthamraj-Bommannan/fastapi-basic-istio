from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from exceptions.exception_handler import UnauthorizedException
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from schemas import UserRegister, UserLogin, Token, UserResponse
import services.auth_service as auth_service
from utils.jwt_handler import verify_token
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """Get current authenticated user from JWT token."""
    token = credentials.credentials
    payload = verify_token(token)
    
    if payload is None:
        raise UnauthorizedException("Could not validate credentials")
    
    email: str = payload.get("sub")
    if email is None:
        raise UnauthorizedException("Could not validate credentials")
    
    user = await auth_service.get_user_by_email(db, email)
    if user is None:
        raise UnauthorizedException("Could not validate credentials")
    
    return user

@router.post("/register", response_model=UserResponse)
async def register(user: UserRegister, db: AsyncSession = Depends(get_db)):
    """Register a new user."""
    logger.info(f"Registration request received for email: {user.email}")
    try:
        result = await auth_service.register_user(db, user)
        logger.info(f"Registration endpoint completed successfully for email: {user.email}")
        return result
    except Exception as e:
        logger.error(f"Registration endpoint failed for email: {user.email} - Error: {str(e)}")
        raise

@router.post("/login", response_model=Token)
async def login(user_credentials: UserLogin, db: AsyncSession = Depends(get_db)):
    """Login user and return access token."""
    logger.info(f"Login request received for email: {user_credentials.email}")
    
    try:
        user = await auth_service.authenticate_user(
            db, user_credentials.email, user_credentials.password
        )
        
        if not user:
            logger.warning(f"Login failed - Invalid credentials for email: {user_credentials.email}")
            raise UnauthorizedException("Incorrect email or password")
        
        token_result = await auth_service.create_user_token(user)
        logger.info(f"Login endpoint completed successfully for email: {user_credentials.email}")
        return token_result
        
    except UnauthorizedException:
        raise
    except Exception as e:
        logger.error(f"Login endpoint failed for email: {user_credentials.email} - Error: {str(e)}")
        raise

@router.post("/logout")
async def logout():
    """Logout user (client should discard the token)."""
    logger.info("Logout request received")
    return {"message": "Successfully logged out"}

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current user information."""
    logger.info(f"User info request for user ID: {current_user.get('id')}, Email: {current_user.get('email')}")
    return current_user