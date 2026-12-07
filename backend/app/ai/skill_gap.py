from collections import Counter
from typing import Any
from sqlalchemy.orm import Session, joinedload
from app.models import User, UserSkill


def _normalize(name: str) -> str:
    return name.strip().lower()


def compute_skill_gap(
    db: Session,
    required_skills: list[str],
    team_member_ids: list[int],
    required_roles: list[str] | None = None,
) -> dict[str, Any]:
    """
    Computes exact skill coverage, missing skills, partially covered skills,
    redundant skills, and category distribution directly from SQLite UserSkill records.
    """
    clean_required = []
    seen = set()
    for skill in required_skills:
        s = skill.strip()
        if s and s.lower() not in seen:
            clean_required.append(s)
            seen.add(s.lower())

    if not clean_required:
        return {
            "required_skills": [],
            "covered_skills": [],
            "partially_covered_skills": [],
            "missing_skills": [],
            "redundant_skills": [],
            "missing_roles": required_roles or [],
            "coverage_percentage": 0.0,
            "category_breakdown": [],
            "role_distribution": [],
            "team_size": len(team_member_ids),
        }

    members = []
    if team_member_ids:
        members = (
            db.query(User)
            .options(joinedload(User.user_skills).joinedload(UserSkill.skill))
            .filter(User.id.in_(team_member_ids))
            .all()
        )

    # Map skill_lower -> list of (member_name, proficiency, category)
    team_skill_map: dict[str, list[dict[str, Any]]] = {}
    role_counter = Counter()
    skill_categories: dict[str, str] = {}

    for m in members:
        for role in (m.preferred_roles or []):
            role_counter[role] += 1
        for us in m.user_skills:
            if not us.skill:
                continue
            key = _normalize(us.skill.name)
            skill_categories[key] = us.skill.category
            team_skill_map.setdefault(key, []).append(
                {
                    "user_id": m.id,
                    "name": m.name,
                    "proficiency": us.proficiency,
                    "skill_name": us.skill.name,
                }
            )

    covered = []
    partial = []
    missing = []
    redundant = []

    for req in clean_required:
        key = _normalize(req)
        holders = team_skill_map.get(key, [])
        if not holders:
            missing.append(req)
        else:
            max_prof = max(h["proficiency"] for h in holders)
            if max_prof >= 3:
                covered.append(
                    {
                        "skill": req,
                        "max_proficiency": max_prof,
                        "holders": [h["name"] for h in holders],
                    }
                )
            else:
                partial.append(
                    {
                        "skill": req,
                        "max_proficiency": max_prof,
                        "holders": [h["name"] for h in holders],
                        "note": "Only beginner proficiency (1-2/5) on current team",
                    }
                )
            if len(holders) >= 2:
                redundant.append(
                    {
                        "skill": req,
                        "count": len(holders),
                        "holders": [h["name"] for h in holders],
                    }
                )

    coverage_score = ((len(covered) + 0.5 * len(partial)) / len(clean_required)) * 100.0
    coverage_percentage = round(coverage_score, 1)

    # Category breakdown for RadarChart & progress bars using skill_catalog categories
    from app.ai.skill_catalog import SKILL_CATALOG

    catalog_cat_lookup = {k.lower(): v["category"] for k, v in SKILL_CATALOG.items()}
    cat_totals: dict[str, dict[str, float]] = {}

    for req in clean_required:
        key = _normalize(req)
        cat = skill_categories.get(key) or catalog_cat_lookup.get(key, "General")
        if cat not in cat_totals:
            cat_totals[cat] = {"required": 0, "covered_weight": 0.0}
        cat_totals[cat]["required"] += 1
        holders = team_skill_map.get(key, [])
        if holders:
            max_p = max(h["proficiency"] for h in holders)
            cat_totals[cat]["covered_weight"] += 1.0 if max_p >= 3 else 0.5

    category_breakdown = [
        {
            "category": cat,
            "required_count": int(vals["required"]),
            "coverage": round((vals["covered_weight"] / vals["required"]) * 100.0, 1),
        }
        for cat, vals in cat_totals.items()
    ]

    # Missing roles check
    team_roles_lower = {r.lower() for r in role_counter.keys()}
    missing_roles = []
    for rr in (required_roles or []):
        if rr.lower() not in team_roles_lower:
            # Also match partial role keywords like "frontend" or "machine learning"
            keywords = [w for w in rr.lower().split() if len(w) > 3]
            if not any(any(kw in tr for tr in team_roles_lower) for kw in keywords):
                missing_roles.append(rr)

    role_distribution = [{"role": role, "count": cnt} for role, cnt in role_counter.items()]

    return {
        "required_skills": clean_required,
        "covered_skills": covered,
        "partially_covered_skills": partial,
        "missing_skills": missing,
        "redundant_skills": redundant,
        "missing_roles": missing_roles,
        "coverage_percentage": coverage_percentage,
        "category_breakdown": category_breakdown,
        "role_distribution": role_distribution,
        "team_size": len(members),
    }
