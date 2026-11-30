from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from .database import get_db
from . import models
from .security import verify_token

bearer_scheme=HTTPBearer()

def get_current_user(
    credentials:HTTPAuthorizationCredentials=Depends(bearer_scheme),
    db:Session=Depends(get_db)
):
    token=credentials.credentials
    payload=verify_token(token)
    username=payload.get("sub")
    current_user=db.query(models.User).filter(
        (models.User.username==username)
    ).first()
    
    if username is None:
        raise HTTPException(status_code=401,detail="Invaild token")
    
    if current_user is None:
        raise HTTPException(status_code=401,detail="User not found")
    
    return current_user