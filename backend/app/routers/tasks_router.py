from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from app.auth import get_current_user
from app.database import get_db
from app.models import Project, Task, TeamMember, User
from app.schemas import TaskCreateRequest, TaskOut, TaskUpdateRequest

router = APIRouter(tags=["Team Workspace Tasks"])

VALID_STATUSES = {"To Do", "In Progress", "Completed"}


def serialize_task(task: Task) -> TaskOut:
    return TaskOut(
        id=task.id,
        project_id=task.project_id,
        title=task.title,
        description=task.description or "",
        assigned_to=task.assigned_to,
        assignee_name=task.assignee.name if task.assignee else None,
        status=task.status,
        priority=task.priority,
        created_at=task.created_at,
    )


def _assert_project_access(db: Session, project_id: int, user_id: int) -> Project:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    is_member = (
        project.owner_id == user_id
        or db.query(TeamMember)
        .filter(TeamMember.project_id == project_id, TeamMember.user_id == user_id)
        .first()
        is not None
    )
    if not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project team members can modify workspace tasks.",
        )
    return project


@router.get("/api/projects/{project_id}/tasks", response_model=list[TaskOut])
def list_project_tasks(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    tasks = (
        db.query(Task)
        .options(joinedload(Task.assignee))
        .filter(Task.project_id == project_id)
        .order_by(Task.created_at.asc())
        .all()
    )
    return [serialize_task(t) for t in tasks]


@router.post("/api/projects/{project_id}/tasks", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_project_task(
    project_id: int,
    payload: TaskCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _assert_project_access(db, project_id, current_user.id)
    if payload.status not in VALID_STATUSES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid task status")

    task = Task(
        project_id=project_id,
        title=payload.title.strip(),
        description=payload.description.strip(),
        assigned_to=payload.assigned_to,
        priority=payload.priority,
        status=payload.status,
    )
    db.add(task)
    db.commit()
    loaded = db.query(Task).options(joinedload(Task.assignee)).filter(Task.id == task.id).first()
    return serialize_task(loaded)


@router.put("/api/tasks/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    payload: TaskUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    _assert_project_access(db, task.project_id, current_user.id)

    if payload.status is not None:
        if payload.status not in VALID_STATUSES:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid task status")
        task.status = payload.status
    if payload.title is not None:
        task.title = payload.title.strip()
    if payload.description is not None:
        task.description = payload.description.strip()
    if payload.priority is not None:
        task.priority = payload.priority
    if payload.assigned_to is not None:
        task.assigned_to = payload.assigned_to if payload.assigned_to > 0 else None

    db.commit()
    loaded = db.query(Task).options(joinedload(Task.assignee)).filter(Task.id == task.id).first()
    return serialize_task(loaded)
