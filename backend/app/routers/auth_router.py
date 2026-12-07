from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from app.auth import create_access_token, get_current_user, hash_password, verify_password
from app.config import get_settings
from app.database import get_db
from app.models import User, UserSkill
from app.schemas import AuthUserOut, LoginRequest, RegisterRequest, SkillItem, TokenResponse

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
settings = get_settings()


def serialize_auth_user(user: User) -> AuthUserOut:
    return AuthUserOut(
        id=user.id,
        name=user.name,
        email=user.email,
        college=user.college,
        department=user.department,
        year=user.year,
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


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        name=payload.name.strip(),
        email=payload.email.lower().strip(),
        password_hash=hash_password(payload.password),
        college=payload.college.strip(),
        department=payload.department.strip(),
        year=payload.year.strip(),
        is_demo=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.email)
    return TokenResponse(access_token=token, user=serialize_auth_user(user))


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = (
        db.query(User)
        .options(joinedload(User.user_skills).joinedload(UserSkill.skill))
        .filter(User.email == payload.email.lower().strip())
        .first()
    )
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token = create_access_token(user.id, user.email)
    return TokenResponse(access_token=token, user=serialize_auth_user(user))


@router.post("/demo-login", response_model=TokenResponse)
def demo_login(db: Session = Depends(get_db)):
    """
    Issues a session for the clearly labelled synthetic demo student profile
    when ENABLE_DEMO_LOGIN=true, without embedding passwords in source code.
    """
    if not settings.ENABLE_DEMO_LOGIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Demo login is disabled in this environment.",
        )

    demo_user = (
        db.query(User)
        .options(joinedload(User.user_skills).joinedload(UserSkill.skill))
        .filter(User.email == settings.DEMO_USER_EMAIL, User.is_demo == True)
        .first()
    )
    if not demo_user:
        demo_user = (
            db.query(User)
            .options(joinedload(User.user_skills).joinedload(UserSkill.skill))
            .filter(User.is_demo == True)
            .first()
        )
    if not demo_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Demo profile not initialized.",
        )

    token = create_access_token(demo_user.id, demo_user.email)
    return TokenResponse(access_token=token, user=serialize_auth_user(demo_user))


@router.get("/me", response_model=AuthUserOut)
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user = (
        db.query(User)
        .options(joinedload(User.user_skills).joinedload(UserSkill.skill))
        .filter(User.id == current_user.id)
        .first()
    )
    return serialize_auth_user(user)
