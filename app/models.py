from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from .database import Base
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy import Boolean

class User(Base):
    __tablename__="users"
    id=Column(Integer,primary_key=True)
    username=Column(String(60),unique=True,nullable=False)
    email=Column(String(80),unique=True,nullable=False)
    hashed_password=Column(String(255),nullable=False)
    created_at=Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False     
    )
    tasks=relationship("Task",back_populates="owner")
    
class Task(Base):
    __tablename__="tasks"
    id= Column(Integer,primary_key=True)
    title= Column(String(150),nullable=False)
    description= Column(String(300),nullable=True)
    completed=Column(Boolean,nullable=False)
    created_at=Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    user_id=Column(Integer,ForeignKey("users.id"),nullable=False)
    owner=relationship("User",back_populates="tasks")
    
        
    