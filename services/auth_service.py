from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from schemas import UserRegister, UserLogin, TokenData
from utils.jwt_handler import verify_password, get_password_hash, create_access_token
from utils.validators import check_unique_user
from exceptions.exception_handler import NotFoundException, InvalidInputException
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)

async def register_user(db: AsyncSession, user: UserRegister):
    """Register a new user with hashed password."""
    logger.info(f"Attempting to register new user with email: {user.email}")
    
    try:
        await check_unique_user(db, user.email, user.mobile_number)
        
        hashed_password = get_password_hash(user.password)
        
        user_data = user.dict()
        user_data["password"] = hashed_password
        user_data["is_active"] = True
        
        query = text("""
            INSERT INTO users (name, email, mobile_number, role, password, is_active)
            VALUES (:name, :email, :mobile_number, :role, :password, :is_active)
            RETURNING id, name, email, mobile_number, role, is_active
        """)
        
        result = await db.execute(query, user_data)
        await db.commit()
        row = result.fetchone()
        user_result = dict(row._mapping)
        
        logger.info(f"User registration successful - ID: {user_result['id']}, Name: {user_result['name']}, Email: {user_result['email']}")
        return user_result
        
    except Exception as e:
        logger.error(f"User registration failed for email: {user.email} - Error: {str(e)}")
        raise

async def authenticate_user(db: AsyncSession, email: str, password: str):
    """Authenticate user by email and password."""
    logger.info(f"Attempting to authenticate user with email: {email}")
    
    try:
        query = text("""
            SELECT id, name, email, mobile_number, role, password, is_active
            FROM users
            WHERE email = :email AND is_active = TRUE
        """)
        
        result = await db.execute(query, {"email": email})
        user = result.fetchone()
        
        if not user:
            logger.warning(f"Authentication failed - User not found for email: {email}")
            return False
        
        user_dict = dict(user._mapping)
        
        if not verify_password(password, user_dict["password"]):
            logger.warning(f"Authentication failed - Invalid password for email: {email}")
            return False
        
        # Remove password from response
        user_dict.pop("password")
        logger.info(f"User authentication successful - ID: {user_dict['id']}, Name: {user_dict['name']}, Email: {user_dict['email']}")
        return user_dict
        
    except Exception as e:
        logger.error(f"Authentication error for email: {email} - Error: {str(e)}")
        return False

async def create_user_token(user_data: dict):
    """Create access token for authenticated user."""
    logger.info(f"Creating access token for user ID: {user_data['id']}, Email: {user_data['email']}")
    
    try:
        access_token_expires = timedelta(minutes=30)
        access_token = create_access_token(
            data={"sub": user_data["email"], "user_id": user_data["id"]},
            expires_delta=access_token_expires
        )
        
        token_data = {
            "access_token": access_token,
            "token_type": "bearer",
            "user": user_data
        }
        
        logger.info(f"Access token created successfully for user ID: {user_data['id']}")
        return token_data
        
    except Exception as e:
        logger.error(f"Token creation failed for user ID: {user_data['id']} - Error: {str(e)}")
        raise

async def get_user_by_email(db: AsyncSession, email: str):
    """Get user by email for token validation."""
    logger.info(f"Looking up user by email: {email}")
    
    try:
        query = text("""
            SELECT id, name, email, mobile_number, role, is_active
            FROM users
            WHERE email = :email AND is_active = TRUE
        """)
        
        result = await db.execute(query, {"email": email})
        user = result.fetchone()
        
        if not user:
            logger.warning(f"User not found for email: {email}")
            raise NotFoundException("User not found")
        
        user_data = dict(user._mapping)
        logger.info(f"User found - ID: {user_data['id']}, Name: {user_data['name']}, Email: {user_data['email']}")
        return user_data
        
    except NotFoundException:
        raise
    except Exception as e:
        logger.error(f"Error looking up user by email: {email} - Error: {str(e)}")
        raise