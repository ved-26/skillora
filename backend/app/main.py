import time
from collections import defaultdict
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user
from app.config import get_settings
from app.database import Base, SessionLocal, engine, get_db
from app.models import Invitation, Project, TeamMember, User, UserSkill
from app.routers import (
    ai_router,
    auth_router,
    invitations_router,
    projects_router,
    students_router,
    tasks_router,
)
from app.seed import seed_database

settings = get_settings()

# Simple in-memory sliding-window rate limiter per client IP
RATE_LIMIT_WINDOW_SEC = 60
RATE_LIMIT_MAX_REQUESTS = 180
_request_log: dict[str, list[float]] = defaultdict(list)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="Campus skill exchange, project scoping, and teammate matching platform.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"
    now = time.time()
    recent = [ts for ts in _request_log[client_ip] if now - ts < RATE_LIMIT_WINDOW_SEC]
    if len(recent) >= RATE_LIMIT_MAX_REQUESTS:
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded. Please retry shortly."},
        )
    recent.append(now)
    _request_log[client_ip] = recent
    return await call_next(request)


app.include_router(auth_router.router)
app.include_router(students_router.router)
app.include_router(projects_router.router)
app.include_router(ai_router.router)
app.include_router(invitations_router.router)
app.include_router(tasks_router.router)


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "service": settings.APP_NAME}


@app.get("/api/public-stats")
def public_stats(db: Session = Depends(get_db)):
    """Public statistics for Landing Page (explicitly reports real + synthetic demo counts)."""
    total_builders = db.query(User).count()
    demo_builders = db.query(User).filter(User.is_demo == True).count()
    total_projects = db.query(Project).count()
    total_teams = db.query(TeamMember).count()
    return {
        "total_builders": total_builders,
        "demo_builders": demo_builders,
        "total_projects": total_projects,
        "active_collaborations": total_teams,
        "data_note": "Includes synthetic demonstration profiles and sample campus projects.",
    }


@app.get("/api/dashboard")
def dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total_builders = db.query(User).count()
    demo_builders = db.query(User).filter(User.is_demo == True).count()
    available_collaborators = db.query(User).filter(User.id != current_user.id, User.availability_hours >= 8).count()
    projects_count = db.query(Project).count()
    pending_received = (
        db.query(Invitation)
        .filter(Invitation.receiver_id == current_user.id, Invitation.status == "pending")
        .count()
    )
    pending_sent = (
        db.query(Invitation)
        .filter(Invitation.sender_id == current_user.id, Invitation.status == "pending")
        .count()
    )

    recent_builders = (
        db.query(User)
        .options(joinedload(User.user_skills).joinedload(UserSkill.skill))
        .filter(User.id != current_user.id)
        .order_by(User.created_at.desc())
        .limit(4)
        .all()
    )

    my_projects = (
        db.query(Project)
        .options(joinedload(Project.team_members), joinedload(Project.tasks))
        .all()
    )
    user_projects = [
        p
        for p in my_projects
        if p.owner_id == current_user.id or any(tm.user_id == current_user.id for tm in p.team_members)
    ]

    recent_invs = (
        db.query(Invitation)
        .options(joinedload(Invitation.sender), joinedload(Invitation.receiver), joinedload(Invitation.project))
        .filter((Invitation.sender_id == current_user.id) | (Invitation.receiver_id == current_user.id))
        .order_by(Invitation.created_at.desc())
        .limit(5)
        .all()
    )

    activity = []
    for inv in recent_invs:
        if inv.sender_id == current_user.id:
            activity.append(
                f"Sent collaboration request to {inv.receiver.name} for '{inv.project.title}' ({inv.status})."
            )
        else:
            activity.append(
                f"Received invitation from {inv.sender.name} for '{inv.project.title}' ({inv.status})."
            )
    for p in user_projects[:3]:
        activity.append(f"Active on project '{p.title}' ({len(p.team_members)} team members).")

    return {
        "stats": {
            "total_builders": total_builders,
            "demo_builders": demo_builders,
            "available_collaborators": available_collaborators,
            "projects_created": projects_count,
            "pending_invitations": pending_received + pending_sent,
            "pending_received": pending_received,
        },
        "recent_builders": [
            {
                "id": b.id,
                "name": b.name,
                "department": b.department,
                "year": b.year,
                "availability_hours": b.availability_hours,
                "avatar_color": b.avatar_color,
                "is_demo": b.is_demo,
                "skills": [us.skill.name for us in b.user_skills if us.skill][:4],
            }
            for b in recent_builders
        ],
        "my_projects": [
            {
                "id": p.id,
                "title": p.title,
                "category": p.category,
                "status": p.status,
                "team_size": len(p.team_members),
                "tasks_total": len(p.tasks),
                "tasks_completed": sum(1 for t in p.tasks if t.status == "Completed"),
            }
            for p in user_projects
        ],
        "recent_activity": activity[:6],
        "demo_notice": f"{demo_builders} of {total_builders} builder profiles are synthetic demonstration profiles.",
    }
