from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import Base, engine, get_db
from app.services.risk_engine import analyze_project_risks

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Project Management Copilot",
    description="Project management, progress analytics, and risk analysis API",
    version="0.1.0",
)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Project Management Copilot",
        "status": "Running",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/projects", response_model=schemas.ProjectResponse, status_code=201)
def create_project(
    project: schemas.ProjectCreate,
    db: Session = Depends(get_db),
):
    new_project = models.Project(**project.model_dump())
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    return new_project


@app.get("/projects", response_model=list[schemas.ProjectResponse])
def get_projects(db: Session = Depends(get_db)):
    return db.query(models.Project).order_by(models.Project.id).all()


@app.get("/projects/{project_id}", response_model=schemas.ProjectResponse)
def get_project(project_id: int, db: Session = Depends(get_db)):
    project = db.query(models.Project).filter(
        models.Project.id == project_id
    ).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@app.post(
    "/projects/{project_id}/tasks",
    response_model=schemas.TaskResponse,
    status_code=201,
)
def create_task(
    project_id: int,
    task: schemas.TaskCreate,
    db: Session = Depends(get_db),
):
    project = db.query(models.Project).filter(
        models.Project.id == project_id
    ).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    new_task = models.Task(**task.model_dump(), project_id=project_id)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task


@app.get(
    "/projects/{project_id}/tasks",
    response_model=list[schemas.TaskResponse],
)
def get_tasks(project_id: int, db: Session = Depends(get_db)):
    project = db.query(models.Project).filter(
        models.Project.id == project_id
    ).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    return db.query(models.Task).filter(
        models.Task.project_id == project_id
    ).order_by(models.Task.id).all()


@app.patch("/tasks/{task_id}", response_model=schemas.TaskResponse)
def update_task(
    task_id: int,
    updates: schemas.TaskUpdate,
    db: Session = Depends(get_db),
):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    changes = updates.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="No updates provided")

    for key, value in changes.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)
    return task


@app.get("/projects/{project_id}/analytics")
def project_analytics(
    project_id: int,
    db: Session = Depends(get_db),
):
    project = db.query(models.Project).filter(
        models.Project.id == project_id
    ).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    tasks = project.tasks
    total_tasks = len(tasks)
    completed_tasks = sum(task.status == "Completed" for task in tasks)
    pending_tasks = sum(task.status == "Not Started" for task in tasks)
    in_progress_tasks = sum(task.status == "In Progress" for task in tasks)
    blocked_tasks = sum(task.status == "Blocked" for task in tasks)

    progress = round(completed_tasks / total_tasks * 100, 2) if total_tasks else 0

    return {
        "project_id": project.id,
        "project_name": project.name,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "in_progress_tasks": in_progress_tasks,
        "blocked_tasks": blocked_tasks,
        "completion_percentage": progress,
    }


@app.get("/projects/{project_id}/risks")
def project_risks(
    project_id: int,
    db: Session = Depends(get_db),
):
    project = db.query(models.Project).filter(
        models.Project.id == project_id
    ).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    risks = analyze_project_risks(project)
    return {
        "project_id": project.id,
        "project_name": project.name,
        "total_risks": len(risks),
        "high_risks": sum(risk["severity"] == "High" for risk in risks),
        "medium_risks": sum(risk["severity"] == "Medium" for risk in risks),
        "risks": risks,
    }
