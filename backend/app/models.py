from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False, index=True)
    email = Column(String(180), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    college = Column(String(180), default="Campus Institute of Technology")
    department = Column(String(120), default="Computer Science")
    year = Column(String(40), default="3rd Year")
    bio = Column(Text, default="")
    github_url = Column(String(255), default="")
    portfolio_url = Column(String(255), default="")
    availability_hours = Column(Integer, default=12)
    availability_schedule = Column(String(120), default="Evenings & Weekends")
    preferred_roles = Column(JSON, default=list)
    interests = Column(JSON, default=list)
    previous_projects = Column(JSON, default=list)
    avatar_color = Column(String(32), default="#3B82F6")
    is_demo = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utcnow)

    user_skills = relationship(
        "UserSkill", back_populates="user", cascade="all, delete-orphan"
    )
    owned_projects = relationship("Project", back_populates="owner")
    team_memberships = relationship(
        "TeamMember", back_populates="user", cascade="all, delete-orphan"
    )


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(80), unique=True, nullable=False, index=True)
    category = Column(String(80), nullable=False, index=True)

    user_skills = relationship("UserSkill", back_populates="skill")


class UserSkill(Base):
    __tablename__ = "user_skills"
    __table_args__ = (UniqueConstraint("user_id", "skill_id", name="uq_user_skill"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    proficiency = Column(Integer, default=3)  # 1 (Beginner) to 5 (Advanced)

    user = relationship("User", back_populates="user_skills")
    skill = relationship("Skill", back_populates="user_skills")


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(80), default="Campus Tech")
    complexity = Column(String(40), default="Intermediate")
    status = Column(String(40), default="Planning")
    required_skills = Column(JSON, default=list)
    analysis_json = Column(JSON, default=dict)
    created_at = Column(DateTime, default=utcnow)

    owner = relationship("User", back_populates="owned_projects")
    requirements = relationship(
        "ProjectRequirement", back_populates="project", cascade="all, delete-orphan"
    )
    team_members = relationship(
        "TeamMember", back_populates="project", cascade="all, delete-orphan"
    )
    invitations = relationship(
        "Invitation", back_populates="project", cascade="all, delete-orphan"
    )
    tasks = relationship(
        "Task", back_populates="project", cascade="all, delete-orphan"
    )


class ProjectRequirement(Base):
    __tablename__ = "project_requirements"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(120), nullable=False)
    required_skills = Column(JSON, default=list)
    responsibilities = Column(JSON, default=list)

    project = relationship("Project", back_populates="requirements")


class TeamMember(Base):
    __tablename__ = "team_members"
    __table_args__ = (UniqueConstraint("project_id", "user_id", name="uq_project_member"),)

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    assigned_role = Column(String(120), default="Collaborator")
    joined_at = Column(DateTime, default=utcnow)

    project = relationship("Project", back_populates="team_members")
    user = relationship("User", back_populates="team_memberships")


class Invitation(Base):
    __tablename__ = "invitations"

    id = Column(Integer, primary_key=True, index=True)
    sender_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    receiver_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    proposed_role = Column(String(120), default="Collaborator")
    message = Column(Text, default="")
    status = Column(String(32), default="pending", index=True)  # pending, accepted, rejected, cancelled
    created_at = Column(DateTime, default=utcnow)

    sender = relationship("User", foreign_keys=[sender_id])
    receiver = relationship("User", foreign_keys=[receiver_id])
    project = relationship("Project", back_populates="invitations")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, default="")
    assigned_to = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    status = Column(String(32), default="To Do")  # To Do, In Progress, Completed
    priority = Column(String(24), default="Medium")
    created_at = Column(DateTime, default=utcnow)

    project = relationship("Project", back_populates="tasks")
    assignee = relationship("User", foreign_keys=[assigned_to])
