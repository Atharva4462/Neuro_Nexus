# schemas/auth.py
from pydantic import BaseModel, EmailStr, validator, Field
from typing import Optional
import re

class SignupIn(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")
    domain: Optional[str] = None
    
    @validator('name')
    def validate_name(cls, v):
        if not v or len(v.strip()) < 2:
            raise ValueError('Name must be at least 2 characters long')
        if not re.match(r'^[a-zA-Z\s\-\.]+$', v):
            raise ValueError('Name can only contain letters, spaces, hyphens, and periods')
        return v.strip()
    
    @validator('email')
    def validate_email_format(cls, v):
        # Additional email validation beyond EmailStr
        email_str = str(v).lower()
        
        # Check for common typos in domains
        common_domains = ['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com']
        domain = email_str.split('@')[1] if '@' in email_str else ''
        
        # Warn about suspicious patterns (optional, can be removed)
        if '..' in email_str or email_str.startswith('.') or email_str.endswith('.'):
            raise ValueError('Invalid email format')
            
        return email_str
    
    @validator('password')
    def validate_password_strength(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one number')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')
        return v

class LoginIn(BaseModel):
    email: EmailStr
    password: str
    
    @validator('email')
    def validate_email_format(cls, v):
        email_str = str(v).lower()
        if '..' in email_str or email_str.startswith('.') or email_str.endswith('.'):
            raise ValueError('Invalid email format')
        return email_str

class UserOut(BaseModel):
    id: str
    name: str
    email: EmailStr
    domain: Optional[str] = None

class TokenOut(BaseModel):
    user: UserOut
    accessToken: str

class GoogleAuthRequest(BaseModel):
    credential: str  # Google OAuth token
