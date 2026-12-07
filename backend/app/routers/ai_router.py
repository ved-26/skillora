from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.ai.scoper import analyze_project_statement
from app.ai.skill_gap import compute_skill_gap
from app.ai.smartmatch import recommend_teammates
from app.auth import get_current_user
from app.database import get_db
from app.models import Project, User
from app.schemas import ProjectAnalyzeRequest, SkillGapRequest, SmartMatchRequest

router = APIRouter(prefix="/api/ai", tags=["AI Engine"])


@router.post("/analyze-project")
def analyze_project(
    payload: ProjectAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    team_ids = list(payload.existing_team_member_ids or [])
    if not team_ids:
        team_ids = [current_user.id]

    return analyze_project_statement(
        db=db,
        title=payload.title,
        problem_statement=payload.problem_statement,
        category=payload.category,
        complexity=payload.complexity,
        existing_team_member_ids=team_ids,
    )


@router.post("/skill-gap")
def analyze_skill_gap(
    payload: SkillGapRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return compute_skill_gap(
        db=db,
        required_skills=payload.required_skills,
        team_member_ids=payload.team_member_ids,
        required_roles=payload.required_roles,
    )


@router.post("/recommendations")
def get_recommendations(
    payload: SmartMatchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    title = payload.title
    description = payload.description
    category = payload.category
    complexity = payload.complexity
    required_skills = list(payload.required_skills or [])
    team_ids = list(payload.team_member_ids or [])

    if payload.project_id is not None:
        project = db.query(Project).filter(Project.id == payload.project_id).first()
        if not project:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
        title = title or project.title
        description = description or project.description
        category = project.category
        complexity = project.complexity
        if not required_skills:
            required_skills = list(project.required_skills or [])
        if not team_ids:
            team_ids = [tm.user_id for tm in project.team_members]

    if not team_ids:
        team_ids = [current_user.id]

    return recommend_teammates(
        db=db,
        current_user_id=current_user.id,
        title=title,
        description=description,
        category=category,
        complexity=complexity,
        required_skills=required_skills,
        team_member_ids=team_ids,
        limit=payload.limit,
    )
