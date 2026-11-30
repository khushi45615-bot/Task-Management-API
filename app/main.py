from fastapi import FastAPI
from .database import engine,Base
from .import models
from .routers import auth,tasks



app=FastAPI(title="Task Management API")
app.include_router(auth.router)
app.include_router(tasks.routers)

Base.metadata.create_all(bind=engine)

@app.get("/")
def home():
    return{
        "message":"Task Manager is running"
    }
    
    