# Task Management API

A RESTful Task Management API built using Python and FastAPI.

This project allows users to register,log in,and manage their personal tasks securely.
Each user can acccess and manage only their own tasks using JWT-based authentication.

## Features

-User resgistration and login
-Secure password hashing
-JWT-based authentication
-Create,read,update,and delete tasks (CRUD)
-User-specific task management
-Protected API endpoints
-Input validation using Pydantic
-Automated testing using Pytest
-SQLite database integration

## Tech Stack

-**Language:** Python
-**Framework:** FastAPI
-**Database:** SQLite
-**ORM:** SQLAlchemy
-**Authentication:** JWT(PyJWT)
-**Validation:** Pydantic
-**Testing:** Pytest and HTTPX
-**Server:** Uvicorn

## Installation & Setup

### 1.Clone the repository

```bash
git clone <your-repository-url>
cd Task-Manager
```
### 2.Create a virtual environment

```bash
python -m venv venv
```
### 3.Activate the virtual environment

For Windows:
```bash
venv\Scripts\activate
```
### 4.Install dependencies

```bash
pip intall -r requirements.txt
```
### 5.Configure environment variable

Create a `.env`file in the project root directory:

```env
SECRET_KEY=your-secret-key
```
Replace `your-secret-key`with a securely generated secret key.

### 6.Run the application

```bash
uvicorn app.main:app-reload
```
The API will be available at:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Login and receive JWT token |
| GET | `/auth/me` | Get current logged-in user |

### Tasks

| Method | Endpoint | Description |
|---|---|---|
| POST | `/tasks/` | Create a new task |
| GET | `/tasks/` | Get all tasks of current user |
| GET | `/tasks/{task_id}` | Get a specific task |
| PUT | `/tasks/{task_id}` | Update a task |
| DELETE | `/tasks/{task_id}` | Delete a task |

### Authentication

Protected task endpoints require a valid JWT Bearer token.

Add the token in the Authorization header:

`text
Authorization: Bearer <your_access_token>
`
## Testing

This project includes automated tests using Pytest and FastAPI TestClient.

Run the test suite with:

```bash
pytest -v
```

The test suite covers:

- User registration
- User login
- Task creation
- Fetching all tasks
- Fetching a single task
- Updating tasks
- Deleting tasks
- Unauthorized access
- User data isolation

## Project Structure

```text
Task-Manager/
│
├── app/
│   ├── routers/
│   │   ├── auth.py
│   │   └── tasks.py
│   │
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── security.py
│   └── dependencies.py
│
├── tests/
│   ├── __init__.py
│   └── test_main.py
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```
## Frontend

The project includes a Streamlit-based frontend connected to the FastAPI backend.

### Features
- User Registration and Login
- JWT Authentication
- Add and View Tasks
- Update Task Details
- Mark Tasks as Completed
- Delete Tasks
- Dashboard with Task Statistics

### Setup

1. Install frontend dependencies:

```bash
pip install streamlit requests
```

2. Start the FastAPI backend:

```bash
uvicorn app.main:app --reload
```

3. Open another terminal and run the Streamlit frontend:

```bash
streamlit run frontend/app.py
```

4. Open the local URL displayed in the terminal.

Make sure the backend is running before using the frontend.

## Dashboard Preview

![Task Manager Dashboard](screenshots/dashboard.png)