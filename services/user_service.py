from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from schemas import UserUpdate
from exceptions.exception_handler import NotFoundException
import logging

logger = logging.getLogger(__name__)


async def get_users(db: AsyncSession, skip: int = 0, limit: int = 10):
    logger.info(f"Fetching users list - Skip: {skip}, Limit: {limit}")
    
    try:
        query = text("""
            SELECT id, name, email, mobile_number, role, is_active
            FROM users
            WHERE is_active = TRUE
            ORDER BY id
            OFFSET :skip LIMIT :limit
        """)
        result = await db.execute(query, {"skip": skip, "limit": limit})
        users = [dict(row._mapping) for row in result.fetchall()]
        
        logger.info(f"Successfully fetched {len(users)} users")
        return users
        
    except Exception as e:
        logger.error(f"Failed to fetch users list - Error: {str(e)}")
        raise


async def get_user_by_id(db: AsyncSession, user_id: int):
    logger.info(f"Fetching user by ID: {user_id}")
    
    try:
        query = text("""
            SELECT id, name, email, mobile_number, role, is_active
            FROM users
            WHERE id = :user_id AND is_active = TRUE
        """)
        result = await db.execute(query, {"user_id": user_id})
        row = result.fetchone()
        
        if not row:
            logger.warning(f"User not found for ID: {user_id}")
            raise NotFoundException("User not found")
        
        user_data = dict(row._mapping)
        logger.info(f"Successfully fetched user - ID: {user_data['id']}, Name: {user_data['name']}, Email: {user_data['email']}")
        return user_data
        
    except NotFoundException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch user ID: {user_id} - Error: {str(e)}")
        raise


async def update_user(db: AsyncSession, user_id: int, user_data: UserUpdate):
    logger.info(f"Updating user ID: {user_id} with fields: {list(user_data.dict(exclude_unset=True).keys())}")
    
    try:
        fields = {k: v for k, v in user_data.dict(exclude_unset=True).items()}
        if not fields:
            logger.warning(f"No fields to update for user ID: {user_id}")
            raise NotFoundException("User not found")

        set_clause = ", ".join([f"{key} = :{key}" for key in fields.keys()])
        fields["user_id"] = user_id

        query = text(f"""
            UPDATE users
            SET {set_clause}
            WHERE id = :user_id AND is_active = TRUE
            RETURNING id, name, email, mobile_number, role, is_active
        """)
        result = await db.execute(query, fields)
        await db.commit()
        row = result.fetchone()
        
        if not row:
            logger.warning(f"User not found for update - ID: {user_id}")
            raise NotFoundException("User not found")
        
        updated_user = dict(row._mapping)
        logger.info(f"User updated successfully - ID: {updated_user['id']}, Name: {updated_user['name']}, Email: {updated_user['email']}")
        return updated_user
        
    except NotFoundException:
        raise
    except Exception as e:
        logger.error(f"Failed to update user ID: {user_id} - Error: {str(e)}")
        raise



async def delete_user(db: AsyncSession, user_id: int):
    """Soft delete: mark is_active = FALSE."""
    logger.info(f"Soft deleting user ID: {user_id}")
    
    try:
        query = text("""
            UPDATE users
            SET is_active = FALSE
            WHERE id = :user_id AND is_active = TRUE
            RETURNING id, name, email, mobile_number, role, is_active
        """)
        result = await db.execute(query, {"user_id": user_id})
        await db.commit()
        row = result.fetchone()
        
        if not row:
            logger.warning(f"User not found for deletion - ID: {user_id}")
            raise NotFoundException("User not found.")
        
        deleted_user = dict(row._mapping)
        logger.info(f"User soft deleted successfully - ID: {deleted_user['id']}, Name: {deleted_user['name']}, Email: {deleted_user['email']}")
        return deleted_user
        
    except NotFoundException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete user ID: {user_id} - Error: {str(e)}")
        raise
