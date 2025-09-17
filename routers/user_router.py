from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from schemas import UserResponse, UserUpdate
import services.user_service as user_service
from typing import List
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/list-users", response_model=List[UserResponse])
async def list_users(skip: int = 0, limit: int = 10, db: AsyncSession = Depends(get_db)):
    logger.info(f"List users request - Skip: {skip}, Limit: {limit}")
    try:
        result = await user_service.get_users(db, skip, limit)
        logger.info(f"List users endpoint completed successfully - Returned {len(result)} users")
        return result
    except Exception as e:
        logger.error(f"List users endpoint failed - Error: {str(e)}")
        raise


@router.get("/get-user/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    logger.info(f"Get user request for ID: {user_id}")
    try:
        result = await user_service.get_user_by_id(db, user_id)
        logger.info(f"Get user endpoint completed successfully for ID: {user_id}")
        return result
    except Exception as e:
        logger.error(f"Get user endpoint failed for ID: {user_id} - Error: {str(e)}")
        raise


@router.put("/update-user/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_data: UserUpdate, db: AsyncSession = Depends(get_db)):
    logger.info(f"Update user request for ID: {user_id}")
    try:
        result = await user_service.update_user(db, user_id, user_data)
        logger.info(f"Update user endpoint completed successfully for ID: {user_id}")
        return result
    except Exception as e:
        logger.error(f"Update user endpoint failed for ID: {user_id} - Error: {str(e)}")
        raise


@router.delete("/delete-user/{user_id}", response_model=UserResponse)
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)):
    logger.info(f"Delete user request for ID: {user_id}")
    try:
        result = await user_service.delete_user(db, user_id)
        logger.info(f"Delete user endpoint completed successfully for ID: {user_id}")
        return JSONResponse(
            content={"message": "User deleted successfully"}
        )
    except Exception as e:
        logger.error(f"Delete user endpoint failed for ID: {user_id} - Error: {str(e)}")
        raise
