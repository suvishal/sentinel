from enum import Enum
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import Optional


class LogLevel(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class LogCreate(BaseModel):
    level: LogLevel
    service: str = Field(..., min_length=1, max_length=100)
    message: str = Field(..., min_length=1)
    

class LogUpdate(BaseModel):
    level: LogLevel
    service: str = Field(..., min_length=1, max_length=100)
    message: str = Field(..., min_length=1)
    

class Log(LogCreate):
    id: int
    timestamp: Optional[datetime] = None
    request_id: Optional[str]
    
    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
