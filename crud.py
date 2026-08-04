from sqlalchemy.orm import Session
from sqlalchemy import func
from models.user import User
from models.project import Project
from models.task import Task

from schemas.user_schema import UserCreate
from schemas.project_schema import ProjectCreate
from schemas.task_schema import TaskCreate


def create_user(db: Session, user: UserCreate):
    new_user = User(
        name=user.name,
        email=user.email
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def get_users(db: Session):
    return db.query(User).all()

def get_users(db: Session):
    return db.query(User).all()


# 👇 YAHAN se (line 26)
def create_project(db: Session, project: ProjectCreate):
    new_project = Project(
        name=project.name,
        owner_id=project.owner_id
    )
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    return new_project


def get_projects(db: Session):
    return db.query(Project).all()

def create_task(db: Session, task: TaskCreate):
    new_task = Task(
        title=task.title,
        description=task.description,
        priority=task.priority,
        due_date=task.due_date,
        project_id=task.project_id
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task
def get_tasks(db: Session):
    return db.query(Task).all()


def get_task(db: Session, task_id: int):
    return db.query(Task).filter(Task.id == task_id).first()

def update_task(db: Session, task_id: int, task: TaskCreate):
    existing_task = db.query(Task).filter(Task.id == task_id).first()

    if existing_task:
        existing_task.title = task.title
        existing_task.description = task.description
        existing_task.priority = task.priority
        existing_task.due_date = task.due_date
        existing_task.project_id = task.project_id

        db.commit()
        db.refresh(existing_task)

    return existing_task
 
def delete_task(db: Session, task_id: int):
    task = db.query(Task).filter(Task.id == task_id).first()

    if task:
        db.delete(task)
        db.commit()

    return task


def get_project_stats(db: Session):
    stats = (
        db.query(
            Project.id,
            Project.name,
            func.count(Task.id).label("task_count")
        )
        .outerjoin(Task, Project.id == Task.project_id)
        .group_by(Project.id, Project.name)
        .all()
    )

    return [
        {
            "id": row.id,
            "name": row.name,
            "task_count": row.task_count
        }
        for row in stats
    ]