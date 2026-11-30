from  fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from ..dependencies import get_current_user
from ..database import get_db
from ..import models,schemas
from ..security import hash_password ,create_access_token,verify_password

router=APIRouter(prefix="/auth",tags=["Authentication"])

@router.post("/register",response_model=schemas.UserResponse)
def register_user(user:schemas.UserCreate,db:Session=Depends(get_db)):
    existing_user=db.query(models.User).filter(
        (models.User.username==user.username)|
        (models.User.email==user.email)
    ).first()
    
    if existing_user:
        raise HTTPException(status_code=400,detail="Username or Email already exists")
    
    hashed_pwd=hash_password(user.password)
    
    new_user=models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_pwd 
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login",response_model=schemas.TokenResponse)
def login_users(user:schemas.UserLogin,db:Session=Depends(get_db)):
    login_user=db.query(models.User).filter(
        (models.User.username==user.username)
    ).first()
    
    if not login_user:
        raise HTTPException(status_code=401,detail="Invalid username or password")
    
    verify_pwd=verify_password(user.password,login_user.hashed_password)
    
    if not verify_pwd:
        raise HTTPException(status_code=401,detail="Invalid username or password")
    
    access_token=create_access_token(
        data={"sub":login_user.username}
    )
    return{
        "access_token":access_token,
        "token_type":"bearer"
    }
    
@router.get("/me",response_model=schemas.UserResponse)
def read_current_user(current_user:models.User=Depends(get_current_user)):
    return current_user
        
    
    
        
    

    
    
    
    
