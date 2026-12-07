from typing import Any
from sqlalchemy.orm import Session, joinedload
from app.ai.skill_gap import compute_skill_gap
from app.ai.text_similarity import tfidf_similarities
from app.models import User, UserSkill


COMPLEXITY_TARGET_HOURS = {
    "Beginner": 8,
    "Intermediate": 12,
    "Advanced": 18,
}


def _experience_score(user: User) -> float:
    """
    Normalizes candidate experience to 0-100 using documented previous projects,
    academic seniority, and average skill proficiency.
    """
    prev_count = len(user.previous_projects or [])
    project_pts = min(prev_count * 18.0, 54.0)  # up to 3 projects = 54 pts

    year_map = {
        "1st Year": 12.0,
        "2nd Year": 18.0,
        "3rd Year": 24.0,
        "4th Year": 28.0,
        "Postgraduate": 30.0,
    }
    year_pts = year_map.get(user.year, 18.0)

    profs = [us.proficiency for us in user.user_skills]
    avg_prof = (sum(profs) / len(profs)) if profs else 2.5
    prof_pts = (avg_prof / 5.0) * 16.0

    return round(min(project_pts + year_pts + prof_pts, 100.0), 1)


def _availability_score(student_hours: int, complexity: str) -> float:
    target = COMPLEXITY_TARGET_HOURS.get(complexity, 12)
    ratio = min(max(student_hours, 0) / float(target), 1.0)
    return round(ratio * 100.0, 1)


def _interest_similarity_scores(project_text: str, candidates: list[User]) -> list[float]:
    if not candidates or not project_text.strip():
        return [50.0 for _ in candidates]

    candidate_docs = []
    for c in candidates:
        interests = " ".join(c.interests or [])
        roles = " ".join(c.preferred_roles or [])
        prev = " ".join(
            f"{p.get('title', '')} {p.get('description', '')}"
            for p in (c.previous_projects or [])
            if isinstance(p, dict)
        )
        doc = f"{interests} {roles} {c.bio or ''} {prev}".strip()
        candidate_docs.append(doc if doc else c.department)

    sims = tfidf_similarities(project_text, candidate_docs)

    # Scale cosine similarity smoothly to 0-100 (typical short-text TF-IDF cosine 0..0.45)
    scores = []
    for sim in sims:
        scaled = min(sim / 0.35, 1.0) * 100.0
        scores.append(round(max(scaled, 15.0), 1))
    return scores


def recommend_teammates(
    db: Session,
    current_user_id: int,
    title: str,
    description: str,
    category: str,
    complexity: str,
    required_skills: list[str],
    team_member_ids: list[int],
    limit: int = 8,
) -> dict[str, Any]:
    """
    SmartMatch Weighted Formula:
      Match Score = (0.50 * Skill Coverage) + (0.20 * Availability) + (0.15 * Experience) + (0.15 * Interest)
    All 4 components are normalized to 0-100 and computed from real database records.
    """
    # Ensure current user & existing team members are excluded from recommendations
    exclude_ids = set(team_member_ids or [])
    exclude_ids.add(current_user_id)

    # Compute current team skill gap first so we prioritize MISSING skills
    effective_team = list(set(team_member_ids or [current_user_id]))
    gap_report = compute_skill_gap(
        db=db,
        required_skills=required_skills,
        team_member_ids=effective_team,
    )

    missing_skills = gap_report["missing_skills"]
    partial_skills = [p["skill"] for p in gap_report["partially_covered_skills"]]
    priority_skills = missing_skills if missing_skills else (partial_skills if partial_skills else required_skills)
    priority_lower = {s.lower(): s for s in priority_skills}
    partial_lower = {s.lower(): s for s in partial_skills}
    covered_lower = {c["skill"].lower() for c in gap_report["covered_skills"]}

    candidates = (
        db.query(User)
        .options(joinedload(User.user_skills).joinedload(UserSkill.skill))
        .filter(~User.id.in_(exclude_ids))
        .all()
    )

    if not candidates or not required_skills:
        return {
            "gap_summary": gap_report,
            "recommendations": [],
            "formula": "Match Score = (0.50 × Skill Coverage) + (0.20 × Availability) + (0.15 × Experience) + (0.15 × Interest)",
            "message": "No eligible collaborators or required skills available for matching.",
        }

    project_text = f"{title} {description} {category} {' '.join(required_skills)}"
    interest_scores = _interest_similarity_scores(project_text, candidates)

    scored_results = []
    for idx, candidate in enumerate(candidates):
        cand_skill_map = {
            us.skill.name.lower(): (us.skill.name, us.proficiency)
            for us in candidate.user_skills
            if us.skill
        }

        contributed_missing = []
        upgraded_partial = []
        redundant_overlap = []

        weighted_skill_hits = 0.0
        for req_low, req_orig in priority_lower.items():
            if req_low in cand_skill_map:
                orig_name, prof = cand_skill_map[req_low]
                # Proficiency multiplier: 1->0.45, 2->0.65, 3->0.82, 4->0.93, 5->1.0
                prof_weight = 0.35 + (prof * 0.13)
                weighted_skill_hits += min(prof_weight, 1.0)
                contributed_missing.append({"skill": orig_name, "proficiency": prof})

        # Small bonus for upgrading partially covered skills if missing skills already exist
        if missing_skills:
            for p_low in partial_lower:
                if p_low in cand_skill_map and cand_skill_map[p_low][1] >= 3:
                    orig_name, prof = cand_skill_map[p_low]
                    weighted_skill_hits += 0.35
                    upgraded_partial.append({"skill": orig_name, "proficiency": prof})

        for c_low in covered_lower:
            if c_low in cand_skill_map:
                redundant_overlap.append(cand_skill_map[c_low][0])

        # Skip candidates who contribute zero missing/partial/required skills when missing skills exist
        if missing_skills and not contributed_missing and not upgraded_partial:
            continue

        denom = max(len(priority_skills), 1)
        skill_coverage_score = round(min((weighted_skill_hits / denom) * 100.0, 100.0), 1)
        availability_score = _availability_score(candidate.availability_hours, complexity)
        experience_score = _experience_score(candidate)
        interest_score = interest_scores[idx]

        final_score = round(
            (0.50 * skill_coverage_score)
            + (0.20 * availability_score)
            + (0.15 * experience_score)
            + (0.15 * interest_score),
            1,
        )

        # Build transparent explanation
        reasons = []
        if contributed_missing:
            names = ", ".join(item["skill"] for item in contributed_missing[:4])
            if missing_skills:
                reasons.append(f"Directly covers {len(contributed_missing)}/{len(missing_skills)} missing skills ({names})")
            else:
                reasons.append(f"Aligns strongly with required skills ({names})")
        if upgraded_partial:
            names = ", ".join(item["skill"] for item in upgraded_partial[:2])
            reasons.append(f"strengthens partially covered skills ({names})")
        if availability_score >= 85:
            reasons.append(f"strong weekly availability ({candidate.availability_hours} hrs/wk)")
        if interest_score >= 60:
            reasons.append("high domain interest alignment")
        if redundant_overlap and not contributed_missing:
            reasons.append("note: overlaps mostly with already-covered team skills")

        explanation = "; ".join(reasons).capitalize() + "." if reasons else "Balanced profile compatibility."

        scored_results.append(
            {
                "student_id": candidate.id,
                "name": candidate.name,
                "college": candidate.college,
                "department": candidate.department,
                "year": candidate.year,
                "avatar_color": candidate.avatar_color,
                "is_demo": candidate.is_demo,
                "preferred_roles": candidate.preferred_roles or [],
                "availability_hours": candidate.availability_hours,
                "availability_schedule": candidate.availability_schedule,
                "skills": [
                    {
                        "name": us.skill.name,
                        "category": us.skill.category,
                        "proficiency": us.proficiency,
                    }
                    for us in candidate.user_skills
                    if us.skill
                ],
                "match_score": final_score,
                "score_breakdown": {
                    "skill_coverage": skill_coverage_score,
                    "availability": availability_score,
                    "experience": experience_score,
                    "interest": interest_score,
                },
                "contributed_skills": contributed_missing,
                "upgraded_skills": upgraded_partial,
                "overlapping_covered_skills": redundant_overlap,
                "reason": explanation,
            }
        )

    scored_results.sort(key=lambda x: (-x["match_score"], -len(x["contributed_skills"])))
    deduped = []
    seen_ids = set()
    for r in scored_results:
        if r["student_id"] not in seen_ids:
            deduped.append(r)
            seen_ids.add(r["student_id"])
        if len(deduped) >= limit:
            break

    return {
        "gap_summary": gap_report,
        "recommendations": deduped,
        "formula": "Match Score = (0.50 × Skill Coverage) + (0.20 × Availability) + (0.15 × Experience) + (0.15 × Interest)",
        "disclaimer": "Recommendations reflect skill/availability compatibility from self-declared profiles and do not guarantee team outcomes.",
        "message": (
            f"Found {len(deduped)} compatible collaborators prioritizing missing skills."
            if deduped
            else "No candidates found covering the current missing skills."
        ),
    }
