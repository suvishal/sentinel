from fastapi import FastAPI
from fastapi import Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app import crud
from app import schemas
from fastapi import HTTPException
from fastapi import Response
from fastapi import status
from typing import Optional
from fastapi import Query
from datetime import datetime
from sqlalchemy.exc import IntegrityError



app = FastAPI()


@app.get("/")
def root():
    return {
        "message": "Welcome to Sentinel"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.get("/version")
def version():
    return {
        "version": "0.1.0"
    }

@app.post(
    "/auth/register",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user: schemas.UserCreate,
    db: Session = Depends(get_db)
):
    try:
        new_user = crud.create_user(db=db, user=user)

        if new_user is None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )

        return new_user

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

@app.post(
    "/logs",
    response_model=schemas.Log,
    status_code=status.HTTP_201_CREATED
)
def receive_log(
    log: schemas.LogCreate,
    db: Session = Depends(get_db)
):
    return crud.create_log(
        db=db,
        level=log.level,
        service=log.service,
        message=log.message
    )
    
@app.get("/logs", response_model=list[schemas.Log])
def get_logs(
    level: Optional[schemas.LogLevel] = None,
    service: Optional[str] = None,  
    search: Optional[str] = None,
    limit: int = Query(25, ge=1, le=100),
    offset: int = Query(0, ge=0),
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    request_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return crud.get_logs(db=db,
    level=level,
    service=service,
    search=search,
    limit=limit,
    offset=offset,
    start_time=start_time,
    end_time=end_time,
    request_id=request_id
    )

@app.put("/logs/{log_id}", response_model=schemas.Log)
def update_log(
    log_id: int,
    log_update: schemas.LogUpdate,
    db: Session = Depends(get_db)
):
    updated_log = crud.update_log(
        db,
        log_id,
        log_update
    )

    if updated_log is None:
        raise HTTPException(
            status_code=404,
            detail="Log not found"
        )

    return updated_log

@app.delete("/logs/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_log(
    log_id: int,
    db: Session = Depends(get_db)
):
    deleted = crud.delete_log(db, log_id)

    if deleted is None:
        raise HTTPException(
            status_code=404,
            detail="Log not found"
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)


