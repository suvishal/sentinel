from sqlalchemy.orm import Session
from app import schemas
from app import models
from typing import Optional
from datetime import datetime
from app.security import hash_password
import uuid


def create_log(
    db: Session,
    level: str,
    service: str,
    message: str
):

    log = models.Log(
        level=level,
        service=service,
        message=message,
        timestamp=datetime.now(),
        request_id = str(uuid.uuid4())
)
    db.add(log)

    db.commit()

    db.refresh(log)

    return log

def get_logs( db: Session,
    level: Optional[schemas.LogLevel] = None,
    service: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 25,
    offset: int = 0,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    request_id: Optional[str] = None
    ):
    query = db.query(models.Log)
    
    if search:
        query = query.filter(models.Log.message.ilike(f"%{search}%"))
    
    if level:
        query = query.filter(models.Log.level == level)

    if service:
        query = query.filter(models.Log.service == service)
    
    if start_time:
        query = query.filter(models.Log.timestamp >= start_time)

    if end_time:
        query = query.filter(models.Log.timestamp <= end_time)
    
    if request_id:
        query = query.filter(models.Log.request_id == request_id)
    
    query = query.order_by(models.Log.timestamp.asc())
   
    query = query.offset(offset).limit(limit)

    return query.all()
   

def update_log(
    db: Session,
    log_id: int,
    log_update: schemas.LogUpdate
    ):
   
        db_log = db.query(models.Log).filter(
            models.Log.id == log_id
        ).first()
                
        if db_log is None:
            return None
        db_log.level = log_update.level
        db_log.service = log_update.service
        db_log.message = log_update.message

        db.commit()
        db.refresh(db_log)

        return db_log

def delete_log(
    db: Session,
    log_id: int
    ):
     
        db_log = db.query(models.Log).filter(
                models.Log.id == log_id
        ).first()

        if db_log is None:
            return None

        db.delete(db_log)

        db.commit()

        return True

def create_user(db: Session, user: schemas.UserCreate):
    # Check whether the email is already registered
    existing_user = db.query(models.User).filter(
        models.User.email == str(user.email)
    ).first()

    if existing_user:
        return None

    # Hash the password before storing it
    hashed_password = hash_password(user.password)

    db_user = models.User(
        email=str(user.email),
        hashed_password=hashed_password
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user