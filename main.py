from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import time

import models
import schemas
import crud

from database import engine, Base, get_db
from algorithms import (
    insertion_sort,
    binary_search,
    linear_search
)

from ai_parser import parse_task

Base.metadata.create_all(bind=engine)

app = FastAPI(title="TaskFlow API")


origins = [
    "http://127.0.0.1:5500",
    "http://localhost:5500"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "DELETE"
    ],
    allow_headers=[
        "*"
    ]
)


@app.middleware("http")
async def log_requests(request, call_next):

    start = time.time()

    response = await call_next(request)

    process = (time.time() - start) * 1000

    print(
        f"{request.method} {request.url.path} {process:.2f} ms"
    )

    return response

# ---------------- USERS ----------------

@app.post(
    "/users",
    response_model=schemas.UserResponse,
    status_code=201
)
def create_user(
    user: schemas.UserCreate,
    db: Session = Depends(get_db)
):
    return crud.create_user(db, user)


@app.get(
    "/users",
    response_model=list[schemas.UserResponse]
)
def get_users(
    db: Session = Depends(get_db)
):
    return crud.get_users(db)

# ---------------- PROJECTS ----------------

@app.post(
    "/projects",
    response_model=schemas.ProjectResponse,
    status_code=201
)
def create_project(
    project: schemas.ProjectCreate,
    db: Session = Depends(get_db)
):
    return crud.create_project(db, project)


@app.get(
    "/projects",
    response_model=list[schemas.ProjectResponse]
)
def get_projects(
    db: Session = Depends(get_db)
):
    return crud.get_projects(db)


# ---------------- TASKS ----------------

@app.post(
    "/tasks",
    response_model=schemas.TaskResponse,
    status_code=201
)
def create_task(
    task: schemas.TaskCreate,
    db: Session = Depends(get_db)
):
    return crud.create_task(db, task)


@app.get(
    "/tasks",
    response_model=list[schemas.TaskResponse]
)
def get_tasks(
    db: Session = Depends(get_db)
):
    return crud.get_tasks(db)


@app.get(
    "/tasks/{task_id}",
    response_model=schemas.TaskResponse
)
def get_task(
    task_id: int,
    db: Session = Depends(get_db)
):
    task = crud.get_task(db, task_id)

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return task

# ---------------- UPDATE TASK ----------------

@app.put(
    "/tasks/{task_id}",
    response_model=schemas.TaskResponse
)
def update_task(
    task_id: int,
    task: schemas.TaskUpdate,
    db: Session = Depends(get_db)
):
    updated = crud.update_task(db, task_id, task)

    if updated is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return updated


# ---------------- DELETE TASK ----------------

@app.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db)
):
    deleted = crud.delete_task(db, task_id)

    if deleted is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {
        "message": "Task deleted successfully"
    }


# ---------------- PROJECT STATISTICS ----------------

@app.get("/projects/statistics")
def project_statistics(
    db: Session = Depends(get_db)
):
    stats = crud.project_statistics(db)

    result = []

    for item in stats:
        result.append({
            "project_id": item.id,
            "project_name": item.name,
            "task_count": item.task_count
        })

    return result

# ---------------- SORT TASKS ----------------

@app.get("/tasks/sorted")
def sort_tasks(
    db: Session = Depends(get_db)
):
    tasks = crud.get_tasks(db)

    records = []

    rank = {
        "low": 1,
        "medium": 2,
        "high": 3
    }

    for task in tasks:
        records.append({
            "id": task.id,
            "title": task.title,
            "priority": rank.get(task.priority, 2),
            "status": task.status,
            "due_date": task.due_date
        })

    insertion_sort(records, "priority")

    return records


# ---------------- SEARCH TASK ----------------

@app.get("/tasks/search")
def search_task(
    title: str,
    algo: str = "binary",
    db: Session = Depends(get_db)
):
    tasks = crud.get_tasks(db)

    records = []

    for task in tasks:
        records.append({
            "id": task.id,
            "title": task.title
        })

    if algo == "linear":

        index = linear_search(
            records,
            title,
            "title"
        )

    else:

        insertion_sort(records, "title")

        index = binary_search(
            records,
            title,
            "title"
        )

    if index == -1:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return records[index]


# ---------------- QUICK ADD ----------------

@app.post(
    "/tasks/quick-add",
    status_code=201
)
def quick_add(
    body: schemas.QuickAddRequest,
    db: Session = Depends(get_db)
):

    parsed = parse_task(body.description)

    task = schemas.TaskCreate(
        title=parsed["title"],
        description=body.description,
        priority=parsed["priority"],
        status="pending",
        due_date=parsed["due_date_hint"],
        project_id=body.project_id
    )

    return crud.create_task(
        db,
        task
    )