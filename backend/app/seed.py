"""
Seeds realistic synthetic demonstration profiles (18 fictional student builders),
skills taxonomy, sample projects, tasks, and initial invitations.
All synthetic users are explicitly flagged with is_demo=True.
"""
import secrets
from sqlalchemy.orm import Session
from app.auth import hash_password
from app.ai.skill_catalog import SKILL_CATALOG
from app.models import Invitation, Project, Skill, Task, TeamMember, User, UserSkill


SYNTHETIC_STUDENTS = [
    {
        "name": "Aarav Mehta",
        "email": "aarav.demo@campus.edu",
        "college": "National Institute of Campus Engineering",
        "department": "Computer Science",
        "year": "3rd Year",
        "bio": "ML & Python builder interested in healthcare AI, NLP, and campus automation.",
        "github_url": "https://github.com/aarav-mehta-demo",
        "portfolio_url": "https://aarav-demo.example.com",
        "availability_hours": 14,
        "availability_schedule": "Weekday Evenings & Weekends",
        "preferred_roles": ["Machine Learning Developer", "Backend Developer"],
        "interests": ["Healthcare AI", "NLP", "Campus Sustainability"],
        "previous_projects": [
            {"title": "MedTriage Predictor", "description": "Scikit-learn triage classifier with Pandas data pipeline"},
            {"title": "Campus Bus ETA", "description": "Python FastAPI route estimator"},
        ],
        "avatar_color": "#3B82F6",
        "skills": [("Python", 5), ("Machine Learning", 5), ("Scikit-learn", 4), ("Pandas", 4), ("FastAPI", 4), ("NLP", 3)],
    },
    {
        "name": "Diya Nair",
        "email": "diya.demo@campus.edu",
        "college": "National Institute of Campus Engineering",
        "department": "Information Technology",
        "year": "3rd Year",
        "bio": "Frontend engineer crafting accessible React dashboards and Tailwind design systems.",
        "github_url": "https://github.com/diya-nair-demo",
        "portfolio_url": "https://diya-ui.example.com",
        "availability_hours": 16,
        "availability_schedule": "Flexible Evenings",
        "preferred_roles": ["Frontend Developer", "UI/UX Designer"],
        "interests": ["EdTech", "Healthcare AI", "Data Visualization"],
        "previous_projects": [
            {"title": "StudySync Portal", "description": "React & Tailwind dashboard for peer study rooms"},
            {"title": "ClinicFlow UI", "description": "Interactive patient intake frontend in React"},
        ],
        "avatar_color": "#8B5CF6",
        "skills": [("React", 5), ("JavaScript", 5), ("Tailwind CSS", 5), ("HTML", 5), ("CSS", 5), ("Data Visualization", 4), ("UI/UX", 4)],
    },
    {
        "name": "Rohan Kulkarni",
        "email": "rohan.demo@campus.edu",
        "college": "State Engineering College",
        "department": "Computer Science",
        "year": "4th Year",
        "bio": "Backend systems & database architect focused on FastAPI, SQL optimization, and security.",
        "github_url": "https://github.com/rohan-kulkarni-demo",
        "portfolio_url": "",
        "availability_hours": 15,
        "availability_schedule": "Weekends & Tue/Thu Nights",
        "preferred_roles": ["Backend Developer", "Database Developer"],
        "interests": ["FinTech", "Healthcare AI", "API Security"],
        "previous_projects": [
            {"title": "LedgerCore API", "description": "FastAPI & SQLite transactional microservice"},
            {"title": "CampusAuth SSO", "description": "JWT & RBAC service"},
        ],
        "avatar_color": "#10B981",
        "skills": [("Python", 5), ("FastAPI", 5), ("SQL", 5), ("Database Design", 5), ("REST APIs", 5), ("Cybersecurity", 4), ("Docker", 3)],
    },
    {
        "name": "Ananya Verma",
        "email": "ananya.demo@campus.edu",
        "college": "National Institute of Campus Engineering",
        "department": "Design & HCI",
        "year": "2nd Year",
        "bio": "Product & UI/UX designer passionate about human-centered campus tools and Figma prototyping.",
        "github_url": "https://github.com/ananya-verma-demo",
        "portfolio_url": "https://ananya-ux.example.com",
        "availability_hours": 12,
        "availability_schedule": "Afternoons & Weekends",
        "preferred_roles": ["UI/UX Designer", "Frontend Developer"],
        "interests": ["EdTech", "Accessibility", "Student Collaboration"],
        "previous_projects": [
            {"title": "HostelHelp UX", "description": "Figma design system for campus maintenance reporting"},
        ],
        "avatar_color": "#EC4899",
        "skills": [("UI/UX", 5), ("Figma", 5), ("HTML", 4), ("CSS", 4), ("Tailwind CSS", 3)],
    },
    {
        "name": "Kabir Sharma",
        "email": "kabir.demo@campus.edu",
        "college": "Metro Institute of Technology",
        "department": "Data Science",
        "year": "4th Year",
        "bio": "Data scientist working on predictive modeling, computer vision, and PyTorch pipelines.",
        "github_url": "https://github.com/kabir-sharma-demo",
        "portfolio_url": "",
        "availability_hours": 18,
        "availability_schedule": "Daily Evenings",
        "preferred_roles": ["Machine Learning Developer", "Data Analyst"],
        "interests": ["Computer Vision", "Healthcare AI", "Smart Campus"],
        "previous_projects": [
            {"title": "RetinaScan AI", "description": "PyTorch medical image classifier"},
            {"title": "Lab Energy Forecast", "description": "Time-series regression with Pandas and NumPy"},
        ],
        "avatar_color": "#6366F1",
        "skills": [("Python", 5), ("PyTorch", 5), ("Deep Learning", 4), ("Computer Vision", 4), ("Pandas", 5), ("NumPy", 5), ("Scikit-learn", 4)],
    },
    {
        "name": "Sneha Iyer",
        "email": "sneha.demo@campus.edu",
        "college": "National Institute of Campus Engineering",
        "department": "Computer Science",
        "year": "3rd Year",
        "bio": "Full-stack developer bridging React TypeScript frontends with FastAPI and PostgreSQL.",
        "github_url": "https://github.com/sneha-iyer-demo",
        "portfolio_url": "https://sneha-builds.example.com",
        "availability_hours": 14,
        "availability_schedule": "Weekends & Mon/Wed",
        "preferred_roles": ["Frontend Developer", "Backend Developer"],
        "interests": ["EdTech", "FinTech", "Open Source"],
        "previous_projects": [
            {"title": "SplitCampus", "description": "TypeScript React + FastAPI group expense splitter"},
            {"title": "NoteVault", "description": "Full-stack markdown notes sharing platform"},
        ],
        "avatar_color": "#0EA5E9",
        "skills": [("React", 4), ("TypeScript", 4), ("JavaScript", 5), ("Python", 4), ("FastAPI", 4), ("SQL", 4), ("REST APIs", 4)],
    },
    {
        "name": "Vikramaditya Rao",
        "email": "vikram.demo@campus.edu",
        "college": "State Engineering College",
        "department": "Electronics & Communication",
        "year": "3rd Year",
        "bio": "IoT & embedded systems enthusiast connecting campus sensors to cloud dashboards.",
        "github_url": "https://github.com/vikram-rao-demo",
        "portfolio_url": "",
        "availability_hours": 16,
        "availability_schedule": "Evenings & Lab Hours",
        "preferred_roles": ["IoT Systems Engineer", "Backend Developer"],
        "interests": ["Campus Sustainability", "Smart IoT", "Energy Monitoring"],
        "previous_projects": [
            {"title": "SmartHostel WattMeter", "description": "ESP32 MQTT energy monitor with Python ingestion API"},
        ],
        "avatar_color": "#F59E0B",
        "skills": [("IoT", 5), ("Python", 4), ("REST APIs", 4), ("Flask", 3), ("SQL", 3)],
    },
    {
        "name": "Meera Joshi",
        "email": "meera.demo@campus.edu",
        "college": "National Institute of Campus Engineering",
        "department": "Computer Science",
        "year": "2nd Year",
        "bio": "Java & Spring Boot backend developer exploring cloud deployments and Docker.",
        "github_url": "https://github.com/meera-joshi-demo",
        "portfolio_url": "",
        "availability_hours": 10,
        "availability_schedule": "Weekends",
        "preferred_roles": ["Backend Developer", "Cloud & DevOps Engineer"],
        "interests": ["FinTech", "Distributed Systems", "Cloud Infrastructure"],
        "previous_projects": [
            {"title": "LibraryQueue API", "description": "Java Spring Boot reservation microservice"},
        ],
        "avatar_color": "#14B8A6",
        "skills": [("Java", 5), ("SQL", 4), ("Docker", 4), ("REST APIs", 4), ("Git", 4)],
    },
    {
        "name": "Arjun Malhotra",
        "email": "arjun.demo@campus.edu",
        "college": "Metro Institute of Technology",
        "department": "Information Technology",
        "year": "4th Year",
        "bio": "Cloud & DevOps lead automating CI/CD pipelines, AWS hosting, and container setups.",
        "github_url": "https://github.com/arjun-malhotra-demo",
        "portfolio_url": "https://arjun-ops.example.com",
        "availability_hours": 12,
        "availability_schedule": "Weekday Nights",
        "preferred_roles": ["Cloud & DevOps Engineer", "Backend Developer"],
        "interests": ["DevOps", "Cybersecurity", "Scalable Web Apps"],
        "previous_projects": [
            {"title": "ZeroDown Deploy", "description": "GitHub Actions + Docker + AWS EC2 deployment template"},
            {"title": "CampusStatus", "description": "Uptime monitor with Node.js and Docker"},
        ],
        "avatar_color": "#64748B",
        "skills": [("Docker", 5), ("AWS", 5), ("CI/CD", 5), ("Git", 5), ("Node.js", 4), ("Cybersecurity", 3)],
    },
    {
        "name": "Priya Deshmukh",
        "email": "priya.demo@campus.edu",
        "college": "National Institute of Campus Engineering",
        "department": "Data Science",
        "year": "3rd Year",
        "bio": "Data analyst turning campus operational data into clear dashboards and insights.",
        "github_url": "https://github.com/priya-deshmukh-demo",
        "portfolio_url": "",
        "availability_hours": 14,
        "availability_schedule": "Evenings & Weekends",
        "preferred_roles": ["Data Analyst", "Database Developer"],
        "interests": ["Campus Sustainability", "EdTech", "Data Visualization"],
        "previous_projects": [
            {"title": "Placement Insights", "description": "Pandas & Plotly analytics dashboard over historical datasets"},
        ],
        "avatar_color": "#A855F7",
        "skills": [("Data Analysis", 5), ("Data Visualization", 5), ("Pandas", 5), ("SQL", 4), ("Python", 4)],
    },
    {
        "name": "Siddharth Bose",
        "email": "siddharth.demo@campus.edu",
        "college": "State Engineering College",
        "department": "Computer Science",
        "year": "3rd Year",
        "bio": "Mobile & React Native developer building offline-friendly campus utility apps.",
        "github_url": "https://github.com/siddharth-bose-demo",
        "portfolio_url": "",
        "availability_hours": 15,
        "availability_schedule": "Flexible",
        "preferred_roles": ["Mobile App Developer", "Frontend Developer"],
        "interests": ["Mobile Apps", "Civic Tech", "Student Safety"],
        "previous_projects": [
            {"title": "CampusRide Share", "description": "React Native carpool app with Node.js API"},
        ],
        "avatar_color": "#EF4444",
        "skills": [("React Native", 5), ("React", 4), ("JavaScript", 4), ("Node.js", 3), ("REST APIs", 4)],
    },
    {
        "name": "Neha Kapoor",
        "email": "neha.demo@campus.edu",
        "college": "National Institute of Campus Engineering",
        "department": "Computer Science",
        "year": "4th Year",
        "bio": "NLP and LLM tinkerer building document extraction and semantic matching engines.",
        "github_url": "https://github.com/neha-kapoor-demo",
        "portfolio_url": "",
        "availability_hours": 12,
        "availability_schedule": "Weekends & Fri Nights",
        "preferred_roles": ["Machine Learning Developer"],
        "interests": ["NLP", "EdTech", "AI Assistants"],
        "previous_projects": [
            {"title": "SyllabusQA", "description": "TF-IDF & transformer question answering over course PDFs"},
        ],
        "avatar_color": "#3B82F6",
        "skills": [("NLP", 5), ("Python", 5), ("Scikit-learn", 5), ("FastAPI", 3), ("TensorFlow", 4)],
    },
    {
        "name": "Devansh Patel",
        "email": "devansh.demo@campus.edu",
        "college": "Metro Institute of Technology",
        "department": "Information Technology",
        "year": "2nd Year",
        "bio": "Node.js & MongoDB developer building real-time collaboration tools.",
        "github_url": "https://github.com/devansh-patel-demo",
        "portfolio_url": "",
        "availability_hours": 18,
        "availability_schedule": "Evenings",
        "preferred_roles": ["Backend Developer", "Frontend Developer"],
        "interests": ["Real-time Apps", "Hackathons", "Gaming Tech"],
        "previous_projects": [
            {"title": "CodeJam Live", "description": "Node.js + React collaborative whiteboard"},
        ],
        "avatar_color": "#22C55E",
        "skills": [("Node.js", 5), ("MongoDB", 5), ("React", 4), ("JavaScript", 5), ("REST APIs", 4)],
    },
    {
        "name": "Ishita Sengupta",
        "email": "ishita.demo@campus.edu",
        "college": "National Institute of Campus Engineering",
        "department": "Design & HCI",
        "year": "3rd Year",
        "bio": "UX researcher and frontend stylist focused on healthcare & accessibility workflows.",
        "github_url": "https://github.com/ishita-sengupta-demo",
        "portfolio_url": "https://ishita-design.example.com",
        "availability_hours": 11,
        "availability_schedule": "Weekends",
        "preferred_roles": ["UI/UX Designer"],
        "interests": ["Healthcare AI", "Accessibility", "Design Systems"],
        "previous_projects": [
            {"title": "CareGuide UX", "description": "Accessible clinic appointment prototype in Figma"},
        ],
        "avatar_color": "#F43F5E",
        "skills": [("UI/UX", 5), ("Figma", 5), ("CSS", 4), ("Tailwind CSS", 3)],
    },
    {
        "name": "Karanveer Singh",
        "email": "karanveer.demo@campus.edu",
        "college": "State Engineering College",
        "department": "Computer Science",
        "year": "4th Year",
        "bio": "Cybersecurity & Django backend engineer passionate about privacy-preserving apps.",
        "github_url": "https://github.com/karanveer-singh-demo",
        "portfolio_url": "",
        "availability_hours": 10,
        "availability_schedule": "Late Evenings",
        "preferred_roles": ["Backend Developer"],
        "interests": ["Cybersecurity", "Privacy", "FinTech"],
        "previous_projects": [
            {"title": "VaultNotes", "description": "Encrypted note sharing with Django & SQL"},
        ],
        "avatar_color": "#0284C7",
        "skills": [("Cybersecurity", 5), ("Python", 4), ("Django", 5), ("SQL", 4), ("Database Design", 4)],
    },
    {
        "name": "Tanvi Kulkarni",
        "email": "tanvi.demo@campus.edu",
        "college": "National Institute of Campus Engineering",
        "department": "Computer Science",
        "year": "1st Year",
        "bio": "Enthusiastic newcomer learning React, HTML/CSS, and Python for campus hackathons.",
        "github_url": "https://github.com/tanvi-kulkarni-demo",
        "portfolio_url": "",
        "availability_hours": 20,
        "availability_schedule": "Flexible",
        "preferred_roles": ["Frontend Developer"],
        "interests": ["EdTech", "Web Development", "UI Design"],
        "previous_projects": [],
        "avatar_color": "#8B5CF6",
        "skills": [("HTML", 4), ("CSS", 4), ("JavaScript", 3), ("React", 2), ("Python", 2)],
    },
    {
        "name": "Aditya Menon",
        "email": "aditya.demo@campus.edu",
        "college": "Metro Institute of Technology",
        "department": "Electronics & Communication",
        "year": "3rd Year",
        "bio": "Flutter mobile developer integrating sensors and Firebase/REST backends.",
        "github_url": "https://github.com/aditya-menon-demo",
        "portfolio_url": "",
        "availability_hours": 14,
        "availability_schedule": "Weekends & Tue/Thu",
        "preferred_roles": ["Mobile App Developer"],
        "interests": ["Smart IoT", "Campus Sustainability", "Mobile Apps"],
        "previous_projects": [
            {"title": "GreenStep", "description": "Flutter campus carbon footprint tracker"},
        ],
        "avatar_color": "#0D9488",
        "skills": [("Flutter", 5), ("REST APIs", 4), ("IoT", 3), ("Git", 4)],
    },
    {
        "name": "Zoya Khan",
        "email": "zoya.demo@campus.edu",
        "college": "National Institute of Campus Engineering",
        "department": "Data Science",
        "year": "Postgraduate",
        "bio": "Database & ML engineer specializing in healthcare analytics and scalable SQL schemas.",
        "github_url": "https://github.com/zoya-khan-demo",
        "portfolio_url": "",
        "availability_hours": 12,
        "availability_schedule": "Weekday Evenings",
        "preferred_roles": ["Database Developer", "Machine Learning Developer"],
        "interests": ["Healthcare AI", "Data Engineering", "Analytics"],
        "previous_projects": [
            {"title": "BioData Warehouse", "description": "Normalized SQLite/Postgres patient analytics store"},
        ],
        "avatar_color": "#7C3AED",
        "skills": [("SQL", 5), ("Database Design", 5), ("Python", 4), ("Pandas", 5), ("Machine Learning", 4)],
    },
]


def seed_database(db: Session) -> None:
    # 1. Seed canonical skills catalog
    skill_objs: dict[str, Skill] = {}
    existing_skills = db.query(Skill).all()
    for sk in existing_skills:
        skill_objs[sk.name.lower()] = sk

    for skill_name, meta in SKILL_CATALOG.items():
        if skill_name.lower() not in skill_objs:
            new_sk = Skill(name=skill_name, category=meta["category"])
            db.add(new_sk)
            db.flush()
            skill_objs[skill_name.lower()] = new_sk

    # 2. Seed synthetic users if empty
    if db.query(User).count() == 0:
        demo_pw_hash = hash_password(secrets.token_urlsafe(24))
        created_users: dict[str, User] = {}

        for stu in SYNTHETIC_STUDENTS:
            user = User(
                name=stu["name"],
                email=stu["email"],
                password_hash=demo_pw_hash,
                college=stu["college"],
                department=stu["department"],
                year=stu["year"],
                bio=stu["bio"],
                github_url=stu["github_url"],
                portfolio_url=stu["portfolio_url"],
                availability_hours=stu["availability_hours"],
                availability_schedule=stu["availability_schedule"],
                preferred_roles=stu["preferred_roles"],
                interests=stu["interests"],
                previous_projects=stu["previous_projects"],
                avatar_color=stu["avatar_color"],
                is_demo=True,
            )
            db.add(user)
            db.flush()
            created_users[stu["email"]] = user

            for sk_name, prof in stu["skills"]:
                sk = skill_objs.get(sk_name.lower())
                if sk:
                    db.add(UserSkill(user_id=user.id, skill_id=sk.id, proficiency=prof))

        # 3. Seed realistic sample projects so Dashboard, SkillGap & Workspace work immediately
        aarav = created_users["aarav.demo@campus.edu"]
        diya = created_users["diya.demo@campus.edu"]
        rohan = created_users["rohan.demo@campus.edu"]
        vikram = created_users["vikram.demo@campus.edu"]

        p1 = Project(
            owner_id=aarav.id,
            title="CarePulse – AI Campus Clinic Triage Assistant",
            description=(
                "Build an AI-powered healthcare web application with machine learning predictions "
                "for campus clinic triage, a React frontend, a Python FastAPI backend, and a relational SQL database."
            ),
            category="Healthcare AI",
            complexity="Intermediate",
            status="Recruiting",
            required_skills=["Python", "Machine Learning", "Scikit-learn", "Pandas", "React", "FastAPI", "SQL", "UI/UX"],
            analysis_json={
                "summary": "AI triage assistant predicting urgency levels and visualizing clinic queue load.",
                "matched_domain": "Healthcare & Clinical AI",
            },
        )
        db.add(p1)
        db.flush()
        db.add(TeamMember(project_id=p1.id, user_id=aarav.id, assigned_role="Machine Learning Developer"))

        db.add_all([
            Task(project_id=p1.id, title="Train symptom risk classifier with Scikit-learn", description="Build preprocessing pipeline in Pandas and validate accuracy.", assigned_to=aarav.id, status="In Progress", priority="High"),
            Task(project_id=p1.id, title="Design React clinic intake dashboard", description="Create accessible intake form and urgency badge UI.", assigned_to=None, status="To Do", priority="High"),
            Task(project_id=p1.id, title="Design SQLite schema for triage logs", description="Store anonymized assessment records cleanly.", assigned_to=None, status="To Do", priority="Medium"),
        ])

        p2 = Project(
            owner_id=aarav.id,
            title="EcoGrid – Smart Hostel Energy & Water Monitor",
            description=(
                "IoT-enabled campus sustainability platform collecting hostel electricity and water sensor "
                "metrics with anomaly forecasting, a FastAPI backend, SQL database, and React analytics charts."
            ),
            category="Campus Sustainability",
            complexity="Advanced",
            status="Active",
            required_skills=["IoT", "Python", "FastAPI", "React", "Data Visualization", "SQL", "Machine Learning"],
            analysis_json={
                "summary": "Real-time campus resource monitor combining IoT telemetry and ML anomaly detection.",
                "matched_domain": "Campus Sustainability & Smart IoT",
            },
        )
        db.add(p2)
        db.flush()
        db.add_all([
            TeamMember(project_id=p2.id, user_id=aarav.id, assigned_role="Machine Learning Developer"),
            TeamMember(project_id=p2.id, user_id=vikram.id, assigned_role="IoT Systems Engineer"),
        ])
        db.add_all([
            Task(project_id=p2.id, title="Configure sensor MQTT/HTTP payload ingestion", description="Connect ESP32 test telemetry to FastAPI endpoint.", assigned_to=vikram.id, status="Completed", priority="High"),
            Task(project_id=p2.id, title="Implement spike anomaly detector", description="Detect abnormal hostel power draws using rolling Z-scores.", assigned_to=aarav.id, status="In Progress", priority="Medium"),
        ])

        # Seed initial invitations so Invitations page immediately shows realistic flows
        db.add_all([
            Invitation(
                sender_id=aarav.id,
                receiver_id=diya.id,
                project_id=p1.id,
                proposed_role="Frontend Developer",
                message="Hi Diya! CarePulse is missing React and UI/UX skills. Would love to collaborate on the clinic dashboard.",
                status="pending",
            ),
            Invitation(
                sender_id=rohan.id,
                receiver_id=aarav.id,
                project_id=p2.id,
                proposed_role="Database Developer",
                message="Happy to help optimize the SQL time-series schema for EcoGrid!",
                status="pending",
            ),
        ])

    db.commit()
