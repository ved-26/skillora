# Skillora — Campus Skill-Swap & Hackathon Team Matchmaker

**Chosen vertical:** Campus
**Live application:** https://skillora-vedantgj-web-2026.onrender.com/

Skillora helps campus students find project and hackathon teammates with complementary skills, interests, and weekly availability. A student describes an idea; the AI Project Scoper suggests roles and skills, then SmartMatch recommends classmates who may fill the gaps.

The hackathon entry is built and submitted by one participant. The product is for campus students who want to form project teams.

## Problem and audience

Students often look for hackathon, coding-contest, and mini-project teammates only within their immediate friend group. This makes it difficult to find classmates with the skills and time a project needs.

The primary users are campus students looking to start or join collaborative projects. Builders can share their skills, preferred roles, interests, project experience, GitHub profile, and weekly availability.

**Target persona:** A student with a hackathon or mini-project idea who cannot find complementary builders beyond their friend group, and needs a quick way to compare skills and weekly availability before inviting teammates.

## Solution and main workflow

1. Create a student profile and list skills, interests, preferred roles, and available hours.
2. Enter a project title and problem statement in the AI Project Scoper.
3. Review suggested skills, a technology stack, role responsibilities, starter tasks, and a roadmap.
4. Save the project and open SmartMatch for ranked teammate recommendations.
5. Review each match's skill coverage, availability, experience, and interest score, then send a collaboration invitation.
6. Search BuilderHub directly when looking for a specific skill or role.

## Matching and scoping logic

- **Project scoping:** Boundary-aware skill phrase matching detects technologies explicitly named in the prompt. A lightweight standard-library TF-IDF and cosine-similarity engine compares the prompt with skill contexts and project archetypes to infer likely domains and skills. Rules map signals to roles, responsibilities, modules, and starter tasks.
- **Teammate matching:** An explainable weighted score combines missing-skill coverage (50%), availability (20%), experience (15%), and interest similarity (15%). Current team members and the requesting student are excluded from candidate results.
- **Input validation:** Pydantic validates API fields and limits; rate limiting returns HTTP 429 when requests exceed the per-IP threshold.

These are recommendation heuristics, not guarantees. Students should review match reasons and confirm interest and availability directly.

## Technology stack

- Frontend: React 18, Vite, Tailwind CSS, React Router, Lucide, Recharts.
- Backend: FastAPI, Pydantic, SQLAlchemy, SQLite, Python standard-library TF-IDF.
- Authentication: JWT session tokens and bcrypt password hashing.

## Local setup

Requirements: Python 3.12 and Node.js 20 or newer.

### Backend

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```

API docs: `http://127.0.0.1:8000/docs`. The API initializes a local SQLite database and synthetic demo profiles at startup. The demo login is available while `ENABLE_DEMO_LOGIN=true`; use the demo-login option on the sign-in screen.

### Frontend

In another terminal:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open the Vite URL shown in the terminal (usually `http://localhost:5173`). Set `VITE_API_URL` in `frontend/.env` if the API is on another address.

## Deployment

The root `render.yaml` deploys both the FastAPI backend and React frontend to Render. The API uses Render's free web-service plan, and the frontend uses its free static-site hosting. The blueprint generates `SECRET_KEY`, enables the synthetic demo login for hackathon exploration, sets the API origin for CORS, and configures React Router fallback routing.

Free Render web services spin down after 15 minutes without traffic, so the API may take about a minute to respond after idle. Their local files are ephemeral; the SQLite database can be reset when the service restarts or spins down. Use synthetic demo data for evaluation and do not rely on free-hosted local SQLite for persistent student accounts.

**Live application URL:** https://skillora-vedantgj-web-2026.onrender.com/

**API and interactive docs:** https://skillora-vedantgj-api-2026.onrender.com/docs

## Assumptions and limitations

- Registration currently validates email syntax but does not verify college-domain ownership or send a mailbox code. A production campus allowlist plus email verification flow still needs to be connected.
- Skills, availability, interests, and GitHub links are self-declared. The prototype does not verify GitHub repositories or contributions. Do not label profiles or repositories as verified yet.
- Demo builder profiles and example data are synthetic and must be presented as demo data.
- Local SQLite is intended for development; configure persistent production storage if account/project data must survive service restarts.
- Recommendations are heuristic and should be reviewed by users before inviting someone.

## Hackathon checklist

- [x] State the Campus vertical, single-participant entry, problem, and target audience.
- [x] Push complete source to a public GitHub repository with one branch and under 10 MB.
- [x] Keep `.env`, credentials, build output, node_modules, virtual environments, and databases out of Git.
- [x] Deploy the Render Blueprint on free service tiers and verify the public site and API health endpoint.
- [x] Smoke-check demo login, project scoping, SmartMatch, and invitation history on the live app.
- [ ] Submit the public repository and live URL through the Hack2skill portal by 2:00 PM IST on 8 December. The latest attempt counts; there are at most two attempts.
