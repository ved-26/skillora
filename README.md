# Skillora — Campus Skill-Swap & Hackathon Team Matchmaker

**Chosen vertical:** Campus
**Live application:** Not deployed yet

Skillora helps campus students find project and hackathon teammates with complementary skills, interests, and weekly availability. A student describes an idea; the AI Project Scoper suggests roles and skills, then SmartMatch recommends classmates who may fill the gaps.

The hackathon entry is built and submitted by one participant. The product is for campus students who want to form project teams.

## Problem and audience

Students often look for hackathon, coding-contest, and mini-project teammates only within their immediate friend group. This makes it difficult to find classmates with the skills and time a project needs.

The primary users are campus students looking to start or join collaborative projects. Builders can share their skills, preferred roles, interests, project experience, GitHub profile, and weekly availability.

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

The repository contains a Render blueprint for the API and Vercel SPA configuration for the frontend.

1. Deploy the `backend` directory as a Render web service using `render.yaml`.
2. Set Render's `CORS_ORIGINS` to the deployed frontend origin. The blueprint generates `SECRET_KEY` and disables demo login in production.
3. Deploy the `frontend` directory to Vercel and set build-time `VITE_API_URL` to the Render API origin.
4. Test registration/login, project analysis, candidate matching, and invitations against the public URLs.

**Live application URL:** Add the tested public URL after deployment.

## Assumptions and limitations

- Registration currently validates email syntax but does not verify college-domain ownership or send a mailbox code. A production campus allowlist plus email verification flow still needs to be connected.
- Skills, availability, interests, and GitHub links are self-declared. The prototype does not verify GitHub repositories or contributions. Do not label profiles or repositories as verified yet.
- Demo builder profiles and example data are synthetic and must be presented as demo data.
- Local SQLite is intended for development; configure persistent production storage if account/project data must survive service restarts.
- Recommendations are heuristic and should be reviewed by users before inviting someone.

## Hackathon checklist

- [ ] Keep the Campus vertical and solo participation clear in the submission.
- [ ] Push complete source to a public GitHub repository with one branch and under 10 MB.
- [ ] Keep `.env`, credentials, build output, node_modules, virtual environments, and databases out of Git.
- [ ] Deploy the frontend and API, test the live workflows, and add the live URL above.
- [ ] Submit the public repository and tested live URL through the Hack2skill portal.
