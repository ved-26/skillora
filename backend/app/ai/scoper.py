import re
from typing import Any
from sqlalchemy.orm import Session
from app.ai.skill_catalog import PROJECT_ARCHETYPES, ROLE_DEFINITIONS, SKILL_CATALOG
from app.ai.skill_gap import compute_skill_gap
from app.ai.text_similarity import tfidf_similarities


def _extract_explicit_skills(text: str) -> tuple[list[str], list[str]]:
    """
    Uses boundary-aware regex matching against our technical skill taxonomy.
    Also captures unknown capitalized tech tokens if explicitly mentioned.
    """
    text_lower = text.lower()
    matched = []
    for canonical, meta in SKILL_CATALOG.items():
        for alias in meta["aliases"]:
            pattern = r"(?<![a-z0-9])" + re.escape(alias.lower()) + r"(?![a-z0-9])"
            if re.search(pattern, text_lower):
                if canonical not in matched:
                    matched.append(canonical)
                break

    # Detect potential unknown frameworks/tools mentioned after keywords like "using" or "with"
    unknown_candidates = []
    for m in re.finditer(r"(?:using|with|via|in)\s+([A-Z][A-Za-z0-9.+-]{2,20})", text):
        token = m.group(1).strip(".,;:")
        known_lower = {k.lower() for k in SKILL_CATALOG}
        all_aliases = {a.lower() for v in SKILL_CATALOG.values() for a in v["aliases"]}
        if token.lower() not in known_lower and token.lower() not in all_aliases:
            if token not in {"React", "Python", "Java", "Campus", "Student", "Build", "Create"}:
                unknown_candidates.append(token)

    return matched, list(dict.fromkeys(unknown_candidates))


def _infer_skills_tfidf(text: str, explicit_skills: list[str], top_k: int = 5) -> tuple[list[str], dict[str, Any]]:
    """
    Uses TF-IDF weighting + cosine similarity over skill contexts and project archetypes
    so implicit requirements (e.g., 'predictive diagnosis' -> Scikit-learn, Pandas) are captured.
    """
    skill_names = list(SKILL_CATALOG.keys())
    skill_docs = [f"{name} {SKILL_CATALOG[name]['category']} {SKILL_CATALOG[name]['context']}" for name in skill_names]
    archetype_docs = [a["text"] for a in PROJECT_ARCHETYPES]

    skill_sims = tfidf_similarities(text, skill_docs)
    arch_sims = tfidf_similarities(text, archetype_docs)

    best_arch_idx = max(range(len(arch_sims)), key=arch_sims.__getitem__)
    best_arch_score = float(arch_sims[best_arch_idx])
    best_archetype = PROJECT_ARCHETYPES[best_arch_idx] if best_arch_score > 0.05 else None

    ranked_indices = sorted(range(len(skill_sims)), key=skill_sims.__getitem__, reverse=True)
    inferred = []
    for idx in ranked_indices:
        if len(inferred) >= top_k:
            break
        score = float(skill_sims[idx])
        candidate = skill_names[idx]
        if score >= 0.06 and candidate not in explicit_skills:
            inferred.append(candidate)

    # Blend strong archetype implied skills only if description shares semantic alignment
    if best_archetype and best_arch_score >= 0.08:
        for imp in best_archetype["implied_skills"]:
            if imp not in explicit_skills and imp not in inferred and len(inferred) < top_k + 3:
                inferred.append(imp)

    return inferred, {
        "matched_domain": best_archetype["domain"] if best_archetype else "General Software System",
        "domain_similarity_score": round(best_arch_score, 3),
        "archetype_modules": best_archetype["modules"] if best_archetype else [],
    }


def analyze_project_statement(
    db: Session,
    title: str,
    problem_statement: str,
    category: str = "Campus Tech",
    complexity: str = "Intermediate",
    existing_team_member_ids: list[int] | None = None,
) -> dict[str, Any]:
    """
    Converts a natural-language project description into structured requirements,
    team roles, responsibilities, task breakdowns, tech stack, roadmap, and skill gap report.
    """
    cleaned = " ".join(problem_statement.strip().split())
    words = [w for w in re.findall(r"[A-Za-z0-9]+", cleaned) if len(w) > 1]

    # Ambiguity & graceful empty/underspecified input handling
    ambiguities = []
    if len(words) < 6:
        ambiguities.append("The problem statement is very brief; specify target users, core features, and platform (web/mobile/IoT).")
    if not any(k in cleaned.lower() for k in ["web", "mobile", "app", "api", "dashboard", "platform", "iot", "hardware", "model", "portal"]):
        ambiguities.append("Target delivery channel (web dashboard, mobile app, API service, or hardware) is not explicitly stated.")
    if not any(k in cleaned.lower() for k in ["student", "user", "patient", "faculty", "admin", "campus", "customer", "doctor", "builder"]):
        ambiguities.append("Primary end-users/personas are not clearly identified.")

    combined_text = f"{title}. {cleaned}. Category: {category}."
    explicit_skills, unknown_tokens = _extract_explicit_skills(combined_text)
    inferred_skills, semantic_meta = _infer_skills_tfidf(combined_text, explicit_skills)

    # Combine explicit + inferred; guarantee core web/DB foundations only when relevant
    all_required_skills = list(dict.fromkeys(explicit_skills + inferred_skills))

    # Ensure sensible baseline if text is extremely vague so user still sees actionable guidance
    is_ambiguous = len(words) < 8 or len(all_required_skills) == 0
    if not all_required_skills:
        all_required_skills = ["Python", "FastAPI", "React", "SQL", "UI/UX"]
        ambiguities.append("No specific technologies were detected; baseline web stack suggestions are shown pending clarification.")

    # Rule-based NLP role & responsibility mapping
    suggested_roles = []
    req_set_lower = {s.lower() for s in all_required_skills}

    for role_name, role_def in ROLE_DEFINITIONS.items():
        triggers = [t for t in role_def["trigger_skills"] if t.lower() in req_set_lower]
        if triggers:
            # Combine matched triggers + essential core skills for that role
            role_skills = list(dict.fromkeys(triggers + role_def["core_skills"]))
            suggested_roles.append(
                {
                    "role": role_name,
                    "skills": role_skills[:5],
                    "matched_signals": triggers,
                    "responsibilities": role_def["responsibilities"],
                }
            )
            # Keep roles' core skills reflected in required_skills
            for cs in role_def["core_skills"]:
                if cs not in all_required_skills and cs in triggers:
                    all_required_skills.append(cs)

    # Ensure Frontend / Backend / Database coherence if a web application is requested
    if any(w in cleaned.lower() for w in ["web app", "web application", "platform", "dashboard", "portal"]):
        role_names = {r["role"] for r in suggested_roles}
        if "Frontend Developer" not in role_names:
            suggested_roles.append(
                {
                    "role": "Frontend Developer",
                    "skills": ROLE_DEFINITIONS["Frontend Developer"]["core_skills"],
                    "matched_signals": ["web interface"],
                    "responsibilities": ROLE_DEFINITIONS["Frontend Developer"]["responsibilities"],
                }
            )
            for s in ["React", "JavaScript", "HTML", "CSS"]:
                if s not in all_required_skills:
                    all_required_skills.append(s)
        if "Backend Developer" not in role_names:
            suggested_roles.append(
                {
                    "role": "Backend Developer",
                    "skills": ROLE_DEFINITIONS["Backend Developer"]["core_skills"],
                    "matched_signals": ["backend API"],
                    "responsibilities": ROLE_DEFINITIONS["Backend Developer"]["responsibilities"],
                }
            )
            for s in ["Python", "FastAPI", "REST APIs"]:
                if s not in all_required_skills:
                    all_required_skills.append(s)
        if ("database" in cleaned.lower() or "persistence" in cleaned.lower() or "records" in cleaned.lower()) and "Database Developer" not in role_names:
            suggested_roles.append(
                {
                    "role": "Database Developer",
                    "skills": ROLE_DEFINITIONS["Database Developer"]["core_skills"],
                    "matched_signals": ["database"],
                    "responsibilities": ROLE_DEFINITIONS["Database Developer"]["responsibilities"],
                }
            )
            for s in ["SQL", "Database Design"]:
                if s not in all_required_skills:
                    all_required_skills.append(s)

    # Limit roles by complexity if too many triggered
    max_roles = 3 if complexity == "Beginner" else (4 if complexity == "Intermediate" else 6)
    suggested_roles = suggested_roles[:max_roles]

    # Recommended Tech Stack grouped by layer
    stack_by_layer: dict[str, list[str]] = {
        "Frontend": [],
        "Backend": [],
        "AI/ML & Data": [],
        "Database": [],
        "Design & DevOps": [],
    }
    for skill in all_required_skills:
        cat = SKILL_CATALOG.get(skill, {}).get("category", "General")
        if cat in ("Frontend", "Mobile"):
            stack_by_layer["Frontend"].append(skill)
        elif cat in ("Backend", "Security", "Hardware/IoT"):
            stack_by_layer["Backend"].append(skill)
        elif cat in ("AI/ML", "Data"):
            stack_by_layer["AI/ML & Data"].append(skill)
        elif cat == "Database":
            stack_by_layer["Database"].append(skill)
        else:
            stack_by_layer["Design & DevOps"].append(skill)
    recommended_tech_stack = {k: v for k, v in stack_by_layer.items() if v}

    # Project modules
    modules = list(semantic_meta["archetype_modules"])
    if not modules:
        modules = [
            f"{title} Core Domain Engine",
            "User Authentication & Role Access",
            "REST API & Persistence Layer",
            "Interactive Frontend Dashboard",
        ]
    if any(r["role"] == "Machine Learning Developer" for r in suggested_roles) and "AI/ML Inference & Explainability Module" not in modules:
        modules.insert(1, "AI/ML Inference & Explainability Module")

    # Development task breakdown mapped to suggested roles
    task_breakdown = []
    for role_item in suggested_roles:
        r_name = role_item["role"]
        if r_name == "Machine Learning Developer":
            task_breakdown.extend([
                {"title": "Prepare dataset & feature pipeline", "role": r_name, "priority": "High", "description": "Clean domain inputs and build TF-IDF / Scikit-learn training & inference pipeline."},
                {"title": "Evaluate model metrics & edge cases", "role": r_name, "priority": "Medium", "description": "Verify prediction consistency, empty-input fallbacks, and explainable outputs."},
            ])
        elif r_name == "Frontend Developer":
            task_breakdown.extend([
                {"title": "Build core UI views & navigation", "role": r_name, "priority": "High", "description": "Implement responsive pages, forms, and state management in React."},
                {"title": "Connect REST endpoints & charts", "role": r_name, "priority": "Medium", "description": "Integrate FastAPI responses with loading, empty, and error states."},
            ])
        elif r_name == "Backend Developer":
            task_breakdown.extend([
                {"title": "Implement FastAPI endpoints & auth", "role": r_name, "priority": "High", "description": "Create Pydantic schemas, JWT authentication, and core REST routes."},
                {"title": "Integrate AI module with API layer", "role": r_name, "priority": "Medium", "description": "Expose structured JSON responses and input validation."},
            ])
        elif r_name == "Database Developer":
            task_breakdown.append(
                {"title": "Design SQLite/SQL schema & seed data", "role": r_name, "priority": "High", "description": "Define relational tables, foreign keys, indexes, and sample records."}
            )
        elif r_name == "UI/UX Designer":
            task_breakdown.append(
                {"title": "Create wireframes & design system", "role": r_name, "priority": "High", "description": "Deliver high-contrast component specs and user flow prototypes."}
            )
        else:
            task_breakdown.append(
                {"title": f"Deliver {r_name} core module", "role": r_name, "priority": "Medium", "description": role_item["responsibilities"][0]}
            )

    # Suggested Development Roadmap
    roadmap = [
        {"phase": "Phase 1: Architecture & Data Setup", "duration": "Days 1–2", "focus": "Finalize database schema, API contracts, and UI wireframes."},
        {"phase": "Phase 2: Core Backend & AI Engine", "duration": "Days 3–5", "focus": "Build FastAPI routes, authentication, and Python ML/NLP processing."},
        {"phase": "Phase 3: Frontend Integration", "duration": "Days 6–8", "focus": "Connect React components, dashboards, and interactive workflows."},
        {"phase": "Phase 4: Testing & Deployment", "duration": "Days 9–10", "focus": "Run end-to-end API/UI tests, configure CORS/env vars, and deploy publicly."},
    ]

    # Skill Gap Report against existing team members
    role_names_list = [r["role"] for r in suggested_roles]
    skill_gap_report = compute_skill_gap(
        db=db,
        required_skills=all_required_skills,
        team_member_ids=existing_team_member_ids or [],
        required_roles=role_names_list,
    )

    summary = (
        f"'{title}' is scoped as a {complexity.lower()}-complexity {category} project aligned with "
        f"{semantic_meta['matched_domain']}. Analysis identified {len(all_required_skills)} key technical skills "
        f"and {len(suggested_roles)} primary team roles."
    )

    return {
        "project_title": title,
        "summary": summary,
        "category": category,
        "complexity": complexity,
        "is_ambiguous": is_ambiguous,
        "ambiguity_notes": ambiguities,
        "unknown_technologies_detected": unknown_tokens,
        "explicit_skills_detected": explicit_skills,
        "inferred_skills_tfidf": inferred_skills,
        "required_skills": all_required_skills,
        "suggested_roles": suggested_roles,
        "project_modules": modules,
        "task_breakdown": task_breakdown,
        "recommended_tech_stack": recommended_tech_stack,
        "development_roadmap": roadmap,
        "skill_gap_report": skill_gap_report,
        "nlp_metadata": {
            "method": "Boundary-aware Skill Taxonomy + TF-IDF Cosine Similarity + Rule-based Role Mapping",
            "matched_domain": semantic_meta["matched_domain"],
            "domain_similarity_score": semantic_meta["domain_similarity_score"],
        },
    }
