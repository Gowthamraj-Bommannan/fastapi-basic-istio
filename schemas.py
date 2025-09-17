from pydantic import BaseModel, EmailStr, constr, validator
from typing import Optional
import re


class UserBase(BaseModel):
    name: str
    email: EmailStr
    mobile_number: constr(min_length=10, max_length=10)
    role: str
    is_active: Optional[bool] = True
    
    @validator('mobile_number')
    def validate_mobile_number(cls, v):
        """Validate mobile number: exactly 10 digits, starts with 6-9, all numbers"""
        if not v:
            raise ValueError('Mobile number is required')
        
        # Check if it's exactly 10 digits
        if len(v) != 10:
            raise ValueError('Mobile number must be exactly 10 digits')
        
        # Check if all characters are digits
        if not v.isdigit():
            raise ValueError('Mobile number must contain only digits')
        
        # Check if it starts with 6, 7, 8, or 9
        if not v.startswith(('6', '7', '8', '9')):
            raise ValueError('Mobile number must start with 6, 7, 8, or 9')
        
        return v

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    mobile_number: Optional[constr(min_length=10, max_length=10)] = None
    role: Optional[str] = None
    
    @validator('mobile_number')
    def validate_mobile_number(cls, v):
        """Validate mobile number: exactly 10 digits, starts with 6-9, all numbers"""
        if v is None:
            return v
            
        if len(v) != 10:
            raise ValueError('Mobile number must be exactly 10 digits')
        
        if not v.isdigit():
            raise ValueError('Mobile number must contain only digits')
        
        if not v.startswith(('6', '7', '8', '9')):
            raise ValueError('Mobile number must start with 6, 7, 8, or 9')
        
        return v

class UserResponse(UserBase):
    id: int

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[EmailStr] = None
    user_id: Optional[int] = None

class UserRegister(UserBase):
    password: str
