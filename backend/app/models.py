from datetime import datetime

from sqlalchemy import Column, Integer, String, Boolean, DateTime
from app.database import Base


class Log(Base):
    __tablename__ = "logs"
    
    id = Column(Integer, primary_key=True, index=True)

    level = Column(String, nullable=False)

    service = Column(String, nullable=False)

    message = Column(String, nullable=False)

    timestamp = Column(DateTime)
    
    request_id = Column(String, index=True)

class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)