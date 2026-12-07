import os
import tempfile
import pytest
from fastapi.testclient import TestClient

# Use isolated temporary SQLite DB for tests
tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
os.environ["DATABASE_URL"] = f"sqlite:///{tmp_db.name}"
os.environ["ENABLE_DEMO_LOGIN"] = "true"

from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health_and_public_stats(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

    stats = client.get("/api/public-stats")
    assert stats.status_code == 200
    assert stats.json()["total_builders"] >= 18


def test_register_login_and_profile_update(client):
    reg = client.post(
        "/api/auth/register",
        json={
            "name": "Test Student",
            "email": "test.student@campus.edu",
            "password": "StrongPassword123!",
            "college": "Test Campus",
            "department": "Computer Science",
            "year": "3rd Year",
        },
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "test.student@campus.edu"

    upd = client.put(
        "/api/students/me",
        headers=headers,
        json={
            "bio": "Building campus ML apps",
            "github_url": "https://github.com/test-student",
            "availability_hours": 14,
            "skills": [
                {"name": "Python", "category": "Backend", "proficiency": 4},
                {"name": "FastAPI", "category": "Backend", "proficiency": 4},
                {"name": "Machine Learning", "category": "AI/ML", "proficiency": 4},
            ],
        },
    )
    assert upd.status_code == 200
    assert len(upd.json()["skills"]) == 3


def test_ai_scoper_skill_gap_and_smartmatch(client):
    login = client.post("/api/auth/demo-login")
    assert login.status_code == 200
    token = login.json()["access_token"]
    user_id = login.json()["user"]["id"]
    headers = {"Authorization": f"Bearer {token}"}

    # 1. AI Scoper produces structured roles & skills
    scoper = client.post(
        "/api/ai/analyze-project",
        headers=headers,
        json={
            "title": "AI Healthcare Triage",
            "problem_statement": "Build an AI-powered healthcare web application with machine learning predictions, a React frontend, a Python backend and a database.",
            "category": "Healthcare AI",
            "complexity": "Intermediate",
        },
    )
    assert scoper.status_code == 200
    data = scoper.json()
    assert "React" in data["required_skills"]
    assert "Python" in data["required_skills"]
    assert len(data["suggested_roles"]) >= 3

    # 2. Different input produces different output
    iot_scoper = client.post(
        "/api/ai/analyze-project",
        headers=headers,
        json={
            "title": "Campus IoT Sensor Grid",
            "problem_statement": "Monitor hostel electricity using Arduino IoT sensors and display analytics charts.",
            "category": "Campus Sustainability",
            "complexity": "Beginner",
        },
    )
    assert iot_scoper.status_code == 200
    assert "IoT" in iot_scoper.json()["required_skills"]

    # 3. Skill Gap calculation from DB
    gap = client.post(
        "/api/ai/skill-gap",
        headers=headers,
        json={
            "required_skills": ["Python", "React", "FastAPI", "SQL", "UI/UX", "Machine Learning"],
            "team_member_ids": [user_id],
        },
    )
    assert gap.status_code == 200
    assert "React" in gap.json()["missing_skills"]
    assert 0 < gap.json()["coverage_percentage"] < 100

    # 4. SmartMatch prioritizes missing skills & excludes current user
    rec = client.post(
        "/api/ai/recommendations",
        headers=headers,
        json={
            "title": "AI Healthcare Triage",
            "description": "React frontend with SQL database and UI/UX",
            "required_skills": ["Python", "React", "FastAPI", "SQL", "UI/UX", "Machine Learning"],
            "team_member_ids": [user_id],
        },
    )
    assert rec.status_code == 200
    recs = rec.json()["recommendations"]
    assert len(recs) > 0
    assert all(r["student_id"] != user_id for r in recs)
    assert recs[0]["match_score"] >= recs[-1]["match_score"]

