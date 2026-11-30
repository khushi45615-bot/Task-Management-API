from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi import HTTPException

from ..database import get_db
from .. import models, schemas
from ..dependencies import get_current_user

routers=APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)

@routers.post("/",response_model=schemas.TaskResponse)
def create_task(
    task:schemas.TaskCreate,
    db:Session=Depends(get_db),
    current_user:models.User=Depends(get_current_user)):
    
    new_task=models.Task(
        title=task.title,
        description=task.description,
        completed=False,
        user_id=current_user.id
    )
    
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

@routers.get("/",response_model=list[schemas.TaskResponse])
def get_tasks(db:Session=Depends(get_db),current_user:models.User=Depends(get_current_user)):
    tasks=db.query(models.Task).filter(
        models.Task.user_id==current_user.id
    ).all()
    return tasks

@routers.get("/{task_id}",response_model=schemas.TaskResponse)
def get_task(
    task_id:int,
    db:Session=Depends(get_db),
    current_user:models.User=Depends(get_current_user)
):
    task=db.query(models.Task).filter(
        (models.Task.id==task_id ) &
        (models.Task.user_id==current_user.id)
    ).first()
    
    if task is None:
        raise HTTPException(status_code=404,detail="Task not found")
    return task

@routers.put("/{task_id}",response_model=schemas.TaskResponse)
def update_task(
    task_id:int,
    updates_task:schemas.TaskUpdate,
    db:Session=Depends(get_db),
    current_user:models.User=Depends(get_current_user)
):
    existing_task=db.query(models.Task).filter(
        (models.Task.id==task_id)&
        (models.Task.user_id==current_user.id)
    ).first()
    
    if existing_task is None:
        raise HTTPException(status_code=404,detail="User_id or Task_id not found")
    
    existing_task.title=updates_task.title
    existing_task.description=updates_task.description
    existing_task.completed=updates_task.completed
    db.commit()
    db.refresh(existing_task)
    return existing_task

@routers.delete("/{task_id}")
def delete_task(
    task_id:int,
    db:Session=Depends(get_db),
    current_user:models.User=Depends(get_current_user)
):
    delete_tasks=db.query(models.Task).filter(
        (models.Task.id==task_id) &
        (models.Task.user_id==current_user.id)
    ).first()
    
    if delete_tasks is None:
        raise HTTPException(status_code=404,detail="Task not found")
    
    db.delete(delete_tasks)
    db.commit()
    return{
        "message":"Task deleted successfully"
    }
    
    
