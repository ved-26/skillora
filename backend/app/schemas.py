import re
from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


GITHUB_REGEX = re.compile(r"^https?://(www\.)?github\.com/[A-Za-z0-9_.-]+/?$")
URL_REGEX = re.compile(r"^https?://[^\s<>\"']+$")


def validate_safe_url(value: Optional[str], github_only: bool = False) -> str:
    if not value:
        return ""
    cleaned = value.strip()
    if not cleaned:
        return ""
    if github_only:
        if not GITHUB_REGEX.match(cleaned):
            raise ValueError("GitHub URL must be a valid https://github.com/<username> link")
    else:
        if not URL_REGEX.match(cleaned):
            raise ValueError("URL must start with http:// or https://")
    return cleaned


class SkillItem(BaseModel):
    name: str = Field(..., min_length=1, max_length=60)
    category: str = Field(default="General", max_length=60)
    proficiency: int = Field(default=3, ge=1, le=5)


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    college: str = Field(default="Campus Institute of Technology", max_length=180)
    department: str = Field(default="Computer Science", max_length=120)
    year: str = Field(default="3rd Year", max_length=40)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class StudentUpdateRequest(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=120)
    college: Optional[str] = Field(None, max_length=180)
    department: Optional[str] = Field(None, max_length=120)
    year: Optional[str] = Field(None, max_length=40)
    bio: Optional[str] = Field(None, max_length=1000)
    github_url: Optional[str] = Field(None, max_length=255)
    portfolio_url: Optional[str] = Field(None, max_length=255)
    availability_hours: Optional[int] = Field(None, ge=1, le=60)
    availability_schedule: Optional[str] = Field(None, max_length=120)
    preferred_roles: Optional[list[str]] = None
    interests: Optional[list[str]] = None
    previous_projects: Optional[list[dict[str, Any]]] = None
    skills: Optional[list[SkillItem]] = None

    @field_validator("github_url")
    @classmethod
    def check_github(cls, v):
        if v is None:
            return v
        return validate_safe_url(v, github_only=True)

    @field_validator("portfolio_url")
    @classmethod
    def check_portfolio(cls, v):
        if v is None:
            return v
        return validate_safe_url(v, github_only=False)


class StudentOut(BaseModel):
    id: int
    name: str
    college: str
    department: str
    year: str
    bio: str
    github_url: str
    portfolio_url: str
    availability_hours: int
    availability_schedule: str
    preferred_roles: list[str]
    interests: list[str]
    previous_projects: list[dict[str, Any]]
    avatar_color: str
    is_demo: bool
    skills: list[SkillItem]
    skills_verified: bool = False  # Always explicit: self-declared skills are not externally verified
    created_at: datetime


class AuthUserOut(StudentOut):
    email: EmailStr


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: AuthUserOut


class ProjectAnalyzeRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    problem_statement: str = Field(..., min_length=5, max_length=5000)
    category: str = Field(default="Campus Tech", max_length=80)
    complexity: str = Field(default="Intermediate", max_length=40)
    existing_team_member_ids: list[int] = Field(default_factory=list)


class ProjectCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=10, max_length=5000)
    category: str = Field(default="Campus Tech", max_length=80)
    complexity: str = Field(default="Intermediate", max_length=40)
    required_skills: list[str] = Field(default_factory=list)
    analysis_json: dict[str, Any] = Field(default_factory=dict)
    initial_tasks: list[dict[str, Any]] = Field(default_factory=list)


class TeamMemberOut(BaseModel):
    id: int
    user_id: int
    name: str
    department: str
    year: str
    assigned_role: str
    avatar_color: str
    is_demo: bool
    skills: list[SkillItem]


class ProjectOut(BaseModel):
    id: int
    owner_id: int
    owner_name: str
    title: str
    description: str
    category: str
    complexity: str
    status: str
    required_skills: list[str]
    analysis_json: dict[str, Any]
    team_members: list[TeamMemberOut]
    task_stats: dict[str, int]
    created_at: datetime


class SkillGapRequest(BaseModel):
    required_skills: list[str] = Field(..., min_length=1)
    required_roles: list[str] = Field(default_factory=list)
    team_member_ids: list[int] = Field(default_factory=list)


class SmartMatchRequest(BaseModel):
    project_id: Optional[int] = None
    title: str = Field(default="", max_length=200)
    description: str = Field(default="", max_length=5000)
    category: str = Field(default="Campus Tech", max_length=80)
    complexity: str = Field(default="Intermediate", max_length=40)
    required_skills: list[str] = Field(default_factory=list)
    team_member_ids: list[int] = Field(default_factory=list)
    limit: int = Field(default=8, ge=1, le=25)


class InvitationCreateRequest(BaseModel):
    receiver_id: int
    project_id: int
    proposed_role: str = Field(default="Collaborator", max_length=120)
    message: str = Field(default="", max_length=600)


class InvitationOut(BaseModel):
    id: int
    sender_id: int
    sender_name: str
    receiver_id: int
    receiver_name: str
    project_id: int
    project_title: str
    proposed_role: str
    message: str
    status: str
    created_at: datetime


class TaskCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    description: str = Field(default="", max_length=1000)
    assigned_to: Optional[int] = None
    priority: str = Field(default="Medium", max_length=24)
    status: str = Field(default="To Do", max_length=32)


class TaskUpdateRequest(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    assigned_to: Optional[int] = None
    priority: Optional[str] = Field(None, max_length=24)
    status: Optional[str] = Field(None, max_length=32)


class TaskOut(BaseModel):
    id: int
    project_id: int
    title: str
    description: str
    assigned_to: Optional[int]
    assignee_name: Optional[str]
    status: str
    priority: str
    created_at: datetime
