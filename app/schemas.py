from pydantic import BaseModel,ConfigDict,Field,EmailStr
from datetime import datetime

class UserCreate(BaseModel):
    username:str=Field(min_length=3,max_length=60)
    email:EmailStr
    password:str=Field(min_length=8)
    
class UserResponse(BaseModel):
    id:int
    username:str=Field(min_length=3,max_length=60)
    email:EmailStr
    created_at:datetime 
    
    model_config=ConfigDict(from_attributes=True) 
    
class TaskCreate(BaseModel):
    title:str=Field(min_length=1,max_length=150)
    description:str|None=Field(default=None,max_length=300)
    
class TaskUpdate(BaseModel):
    title:str=Field(min_length=1,max_length=150)
    description:str|None=Field(default=None,max_length=300)
    completed:bool

class TaskResponse(BaseModel):
    id:int
    title:str=Field(min_length=1,max_length=150)
    description:str|None=Field(default=None,max_length=300)
    completed:bool 
    created_at:datetime
    model_config=ConfigDict(from_attributes=True)       
    
class UserLogin(BaseModel):
    username:str
    password:str
    
class TokenResponse(BaseModel):
    access_token:str
    token_type:str
        
              