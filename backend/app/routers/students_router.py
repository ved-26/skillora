from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload
from app.auth import get_current_user
from app.database import get_db
from app.models import Skill, User, UserSkill
from app.routers.auth_router import serialize_auth_user
from app.schemas import AuthUserOut, SkillItem, StudentOut, StudentUpdateRequest

router = APIRouter(prefix="/api/students", tags=["Students & BuilderHub"])


def serialize_public_student(user: User) -> StudentOut:
    """Only returns public builder profile data (excludes private email/password_hash)."""
    return StudentOut(
        id=user.id,
        name=user.name,
        college=user.college or "",
        department=user.department or "",
        year=user.year or "",
        bio=user.bio or "",
        github_url=user.github_url or "",
        portfolio_url=user.portfolio_url or "",
        availability_hours=user.availability_hours,
        availability_schedule=user.availability_schedule or "",
        preferred_roles=user.preferred_roles or [],
        interests=user.interests or [],
        previous_projects=user.previous_projects or [],
        avatar_color=user.avatar_color or "#3B82F6",
        is_demo=bool(user.is_demo),
        skills=[
            SkillItem(name=us.skill.name, category=us.skill.category, proficiency=us.proficiency)
            for us in user.user_skills
            if us.skill
        ],
        skills_verified=False,
        created_at=user.created_at,
    )


@router.get("", response_model=list[StudentOut])
def list_students(db: Session = Depends(get_db)):
    users = (
        db.query(User)
        .options(joinedload(User.user_skills).joinedload(UserSkill.skill))
        .order_by(User.created_at.desc())
        .all()
    )
    return [serialize_public_student(u) for u in users]


@router.get("/search", response_model=list[StudentOut])
def search_students(
    q: Optional[str] = Query(default=None),
    skill: Optional[str] = Query(default=None),
    role: Optional[str] = Query(default=None),
    min_hours: Optional[int] = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    users = (
        db.query(User)
        .options(joinedload(User.user_skills).joinedload(UserSkill.skill))
        .all()
    )

    results = []
    q_low = q.strip().lower() if q else None
    skill_low = skill.strip().lower() if skill else None
    role_low = role.strip().lower() if role else None

    for u in users:
        u_skills = [us.skill.name.lower() for us in u.user_skills if us.skill]
        u_roles = [r.lower() for r in (u.preferred_roles or [])]

        if skill_low and not any(skill_low in sk for sk in u_skills):
            continue
        if role_low and not any(role_low in rl for rl in u_roles):
            continue
        if min_hours is not None and u.availability_hours < min_hours:
            continue
        if q_low:
            haystack = " ".join([
                u.name,
                u.department or "",
                u.college or "",
                u.bio or "",
                " ".join(u_skills),
                " ".join(u_roles),
                " ".join(u.interests or []),
            ]).lower()
            if q_low not in haystack:
                continue
        results.append(serialize_public_student(u))

    return results


@router.put("/me", response_model=AuthUserOut)
def update_my_profile(
    payload: StudentUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user = (
        db.query(User)
        .options(joinedload(User.user_skills).joinedload(UserSkill.skill))
        .filter(User.id == current_user.id)
        .first()
    )

    update_fields = [
        "name",
        "college",
        "department",
        "year",
        "bio",
        "github_url",
        "portfolio_url",
        "availability_hours",
        "availability_schedule",
        "preferred_roles",
        "interests",
        "previous_projects",
    ]
    for field in update_fields:
        val = getattr(payload, field)
        if val is not None:
            setattr(user, field, val)

    if payload.skills is not None:
        # Replace current user skills cleanly
        db.query(UserSkill).filter(UserSkill.user_id == user.id).delete()
        db.flush()

        seen_skill_ids = set()
        for item in payload.skills:
            clean_name = item.name.strip()
            if not clean_name:
                continue
            skill_obj = db.query(Skill).filter(Skill.name.ilike(clean_name)).first()
            if not skill_obj:
                skill_obj = Skill(name=clean_name, category=item.category.strip() or "General")
                db.add(skill_obj)
                db.flush()
            if skill_obj.id not in seen_skill_ids:
                db.add(
                    UserSkill(
                        user_id=user.id,
                        skill_id=skill_obj.id,
                        proficiency=item.proficiency,
                    )
                )
                seen_skill_ids.add(skill_obj.id)

    db.commit()
    db.refresh(user)
    user = (
        db.query(User)
        .options(joinedload(User.user_skills).joinedload(UserSkill.skill))
        .filter(User.id == current_user.id)
        .first()
    )
    return serialize_auth_user(user)


@router.get("/{student_id}", response_model=StudentOut)
def get_student(student_id: int, db: Session = Depends(get_db)):
    user = (
        db.query(User)
        .options(joinedload(User.user_skills).joinedload(UserSkill.skill))
        .filter(User.id == student_id)
        .first()
    )
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    return serialize_public_student(user)
