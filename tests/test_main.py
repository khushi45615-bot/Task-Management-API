from fastapi.testclient import TestClient
from app.main import app
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db

#temporary database
@pytest.fixture
def client(tmp_path):
    test_db_path=tmp_path/"test.db"
    
    test_engine=create_engine(
        f"sqlite:///{test_db_path}",
        connect_args={"check_same_thread":False}
    )
    
    TestingSessionLocal=sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine
    )
    
    Base.metadata.create_all(bind=test_engine)
    
    def override_get_db():
        db=TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()    
    
    app.dependency_overrides[get_db]=override_get_db   
    with TestClient(app) as test_client:
        yield test_client
        
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()    
         
        

def test_register_user(client):
    response=client.post("/auth/register",json={
        "username":"test_user",
        "email":"test@example.com",
        "password":"testpassword123"
    })
    assert response.status_code==200
    assert response.json()["username"]=="test_user"

def test_login_user(client):
    client.post("/auth/register",json={
        "username":"login_user",
        "email":"login@example.com",
        "password":"testPassword123"   
    })    
    
    response=client.post("/auth/login",json={
        "username":"login_user",
        "password":"testPassword123"
    })
    
    assert response.status_code==200
    assert "access_token" in response.json()
    assert response.json()["token_type"]=="bearer"
    
def test_create_task(client):
    client.post("/auth/register",json={
        "username":"task_user",
        "email":"task@example.com",
        "password":"testPassword123"
    })   
    
    login_response=client.post("/auth/login",json={
        "username":"task_user",
        "password":"testPassword123"
    })
    token=login_response.json()["access_token"]
    
    response=client.post(
        "/tasks/",
        json={
            "title":"Learn Pytest",
            "description":"Write Api tests"
        },
        headers={"Authorization":f"Bearer {token}"}
    ) 
    
    assert response.status_code==200
    assert response.json()["title"]=="Learn Pytest"
    assert response.json()["completed"]is False
    
def test_get_all_tasks(client):
    client.post("/auth/register",json={
        "username":"get_user",
        "email":"get@example.com",
        "password":"testPassword123"
    })  
    
    login_response=client.post("/auth/login",json={
        "username":"get_user",
        "password":"testPassword123"
    }) 
    token=login_response.json()["access_token"] 
    
    headers={"Authorization": f"Bearer {token}"}
    
    client.post("/tasks/",json={
        "title":"Learn FastApi",
        "description":"Practice Api development"
    },headers=headers)
    
    client.post("/tasks/",json={
        "title":"Learn Pytest",
        "description":"Write automated tests"
    },headers=headers)
    response=client.get("/tasks/",headers=headers)
    
    assert response.status_code==200
    assert len(response.json())==2
    assert response.json()[0]["title"]=="Learn FastApi"
    assert response.json()[1]["title"]=="Learn Pytest"
    
def test_update_task(client):
    client.post("/auth/register",json={
        "username":"update_name",
        "email":"update@example.com",
        "password":"testPassword123"
    })  
    
    login_response=client.post("/auth/login",json={
        "username":"update_name",
        "password":"testPassword123" 
    })  
    
    assert login_response.status_code==200
    
    token=login_response.json()["access_token"]
    headers={"Authorization": f"Bearer {token}"}
    
    task_response=client.post("/tasks/",json={
        "title":"Old Title",
        "description":"Old Description"
    },headers=headers)
    
    task_id=task_response.json()["id"]
    
    response=client.put(f"/tasks/{task_id}",json={
        "title":"Updated Title",
        "description":"Updated Description",
        "completed": True
    },headers=headers)
    
    assert response.status_code==200
    assert response.json()["title"]=="Updated Title"
    assert response.json()["completed"]is True
    
def test_delete_task(client):
    client.post("/auth/register",json={
        "username":"delete_user",
        "email":"delete@example.com",
        "password":"testPassword123"
    })
    
    login_response=client.post("/auth/login",json={
        "username":"delete_user",
        "password":"testPassword123"
    })    
    
    assert login_response.status_code==200
    
    token=login_response.json()["access_token"]
    headers={"Authorization": f"Bearer {token}"}
    
    task_response=client.post("/tasks/",json={
        "title":"Delete me",
        "description":"testing delete endpoint"
    },headers=headers)
    task_id=task_response.json()["id"]
    
    response=client.delete(f"/tasks/{task_id}",headers=headers)
    
    assert response.status_code==200
    assert response.json()["message"]=="Task deleted successfully"
    
    get_response=client.get(f"/tasks/{task_id}",headers=headers)
    
    assert get_response.status_code==404
    
def test_get_single_task(client):
    client.post("/auth/register",json={
        "username":"single_user",
        "email":"single@example.com",
        "password":"testPassword123"
    })  
    
    login_response=client.post("/auth/login",json={
        "username":"single_user",
        "password":"testPassword123"
    })  
    
    assert login_response.status_code==200
    
    token= login_response.json()["access_token"]
    headers={"Authorization": f"Bearer {token}"}
    
    task_reponse=client.post("/tasks/",json={
        "title":"My task",
        "description":"Testing single task retrieval"
    },headers=headers)
    
    
    task_id=task_reponse.json()["id"]
    
    response=client.get(f"/tasks/{task_id}",headers=headers)
    
    assert response.status_code==200
    assert response.json()["id"]==task_id
    assert response.json()["title"]=="My task"
    
def test_unauthorized_access(client):
    response=client.get("/tasks/")    
    assert response.status_code==401
    assert response.json()["detail"]=="Not authenticated"
    
def test_user_data_isolation(client):

    # User A registration
    client.post("/auth/register", json={
        "username": "user_a",
        "email": "usera@example.com",
        "password": "testPassword123"
    })

    # User A login
    login_a = client.post("/auth/login", json={
        "username": "user_a",
        "password": "testPassword123"
    })

    token_a = login_a.json()["access_token"]
    headers_a = {"Authorization": f"Bearer {token_a}"}

    # User A creates a task
    task_response = client.post("/tasks/", json={
        "title": "Private Task",
        "description": "This belongs to User A"
    }, headers=headers_a)

    task_id = task_response.json()["id"]

    # User B registration
    client.post("/auth/register", json={
        "username": "user_b",
        "email": "userb@example.com",
        "password": "testPassword123"
    })

    # User B login
    login_b = client.post("/auth/login", json={
        "username": "user_b",
        "password": "testPassword123"
    })


    token_b = login_b.json()["access_token"]
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # User B tries to access User A's task
    response = client.get(
        f"/tasks/{task_id}",
        headers=headers_b
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"    
    