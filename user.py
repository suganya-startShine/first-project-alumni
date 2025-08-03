from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class User:
    id: str
    username: str
    email: str
    full_name: str
    password_hash: str
    is_verified: bool
    is_admin: bool
    profile_completed: bool
    created_at: str
    updated_at: str
    verification_token: Optional[str] = None
    reset_token: Optional[str] = None
    reset_token_expires: Optional[str] = None
    phone: Optional[str] = None
    bio: Optional[str] = None
    location: Optional[str] = None