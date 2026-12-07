from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from app.auth import get_current_user
from app.database import get_db
from app.models import Project, ProjectRequirement, Task, TeamMember, User, UserSkill
from app.schemas import ProjectCreateRequest, ProjectOut, SkillItem, TeamMemberOut

router = APIRouter(prefix="/api/projects", tags=["Projects"])


def serialize_project(project: Project) -> ProjectOut:
    members_out = []
    for tm in project.team_members:
        u = tm.user
        if not u:
            continue
        members_out.append(
            TeamMemberOut(
                id=tm.id,
                user_id=u.id,
                name=u.name,
                department=u.department or "",
                year=u.year or "",
                assigned_role=tm.assigned_role,
                avatar_color=u.avatar_color or "#3B82F6",
                is_demo=bool(u.is_demo),
                skills=[
                    SkillItem(name=us.skill.name, category=us.skill.category, proficiency=us.proficiency)
                    for us in u.user_skills
                    if us.skill
                ],
            )
        )

    tasks = project.tasks or []
    task_stats = {
        "total": len(tasks),
        "todo": sum(1 for t in tasks if t.status == "To Do"),
        "in_progress": sum(1 for t in tasks if t.status == "In Progress"),
        "completed": sum(1 for t in tasks if t.status == "Completed"),
    }

    return ProjectOut(
        id=project.id,
        owner_id=project.owner_id,
        owner_name=project.owner.name if project.owner else "Unknown",
        title=project.title,
        description=project.description,
        category=project.category,
        complexity=project.complexity,
        status=project.status,
        required_skills=project.required_skills or [],
        analysis_json=project.analysis_json or {},
        team_members=members_out,
        task_stats=task_stats,
        created_at=project.created_at,
    )


def _load_project(db: Session, project_id: int) -> Project | None:
    return (
        db.query(Project)
        .options(
            joinedload(Project.owner),
            joinedload(Project.tasks),
            joinedload(Project.team_members)
            .joinedload(TeamMember.user)
            .joinedload(User.user_skills)
            .joinedload(UserSkill.skill),
        )
        .filter(Project.id == project_id)
        .first()
    )


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = Project(
        owner_id=current_user.id,
        title=payload.title.strip(),
        description=payload.description.strip(),
        category=payload.category.strip(),
        complexity=payload.complexity.strip(),
        status="Recruiting",
        required_skills=payload.required_skills,
        analysis_json=payload.analysis_json,
    )
    db.add(project)
    db.flush()

    # Add project creator as initial team member
    db.add(TeamMember(project_id=project.id, user_id=current_user.id, assigned_role="Project Lead"))

    # Persist AI-generated role requirements if supplied
    suggested_roles = (payload.analysis_json or {}).get("suggested_roles", [])
    for role_item in suggested_roles:
        if isinstance(role_item, dict) and role_item.get("role"):
            db.add(
                ProjectRequirement(
                    project_id=project.id,
                    role=role_item["role"],
                    required_skills=role_item.get("skills", []),
                    responsibilities=role_item.get("responsibilities", []),
                )
            )

    # Persist initial tasks if supplied from AI Project Scoper
    for t in payload.initial_tasks:
        if isinstance(t, dict) and t.get("title"):
            db.add(
                Task(
                    project_id=project.id,
                    title=t["title"][:200],
                    description=t.get("description", ""),
                    priority=t.get("priority", "Medium"),
                    status="To Do",
                )
            )

    db.commit()
    loaded = _load_project(db, project.id)
    return serialize_project(loaded)


@router.get("", response_model=list[ProjectOut])
def list_projects(
    mine_only: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    projects = (
        db.query(Project)
        .options(
            joinedload(Project.owner),
            joinedload(Project.tasks),
            joinedload(Project.team_members)
            .joinedload(TeamMember.user)
            .joinedload(User.user_skills)
            .joinedload(UserSkill.skill),
        )
        .order_by(Project.created_at.desc())
        .all()
    )

    if mine_only:
        projects = [
            p
            for p in projects
            if p.owner_id == current_user.id
            or any(tm.user_id == current_user.id for tm in p.team_members)
        ]

    return [serialize_project(p) for p in projects]


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _load_project(db, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return serialize_project(project)
