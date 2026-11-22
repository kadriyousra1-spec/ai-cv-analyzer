from typing import Dict, List, Optional

from similarity import compute_skill_semantic_matrix


def _has_clear_evidence_in_text(skill: str, cv_text: str) -> bool:
    """
    Check whether the CV text contains concrete contextual evidence (such as
    action verbs, experience/projects/tools context) alongside the skill.
    """
    if not skill or not (cv_text or "").strip():
        return False

    text_low = cv_text.lower()
    skill_low = skill.lower()
    if skill_low not in text_low:
        return False

    evidence_cues = [
        "experience", "developed", "built", "implemented", "designed",
        "managed", "led", "worked", "trained", "deployed", "analyzed",
        "created", "automated", "certified", "project", "years",
    ]
    return any(cue in text_low for cue in evidence_cues)


def classify_skills(
    job_skills: List[str],
    cv_skills: List[str],
    strong_threshold: float = 0.72,
    partial_threshold: float = 0.45,
    required_skills: Optional[List[str]] = None,
    preferred_skills: Optional[List[str]] = None,
    job_text: str = "",
    cv_text: str = "",
) -> Dict[str, object]:
    """
    Classify each job skill into 'Strong', 'Partial', or 'Missing' using:
    - Match type (Exact Match, Synonym Match, Semantic Match, Related Skill, Unrelated)
    - Semantic similarity score and thresholds
    - Context/evidence check in CV text (not semantic score alone)
    - Required vs. Preferred distinction when available in the job description
    """
    if not job_skills:
        return {
            "strong": [],
            "partial": [],
            "missing": [],
            "details": [],
            "coverage_score": 0.0,
            "required_coverage_score": 0.0,
            "preferred_coverage_score": 0.0,
        }

    req_set = {s.lower() for s in (required_skills or job_skills)}
    pref_set = {s.lower() for s in (preferred_skills or [])}

    semantic_map = compute_skill_semantic_matrix(
        job_skills=job_skills,
        cv_skills=cv_skills,
        job_text=job_text,
        cv_text=cv_text,
    )

    strong: List[str] = []
    partial: List[str] = []
    missing: List[str] = []
    details: List[Dict[str, object]] = []

    req_points = 0.0
    req_total = 0
    pref_points = 0.0
    pref_total = 0

    for skill in job_skills:
        info = semantic_map.get(skill, {})
        best_match = info.get("best_match")
        sem_score = float(info.get("semantic_score", 0.0) or 0.0)
        match_type = str(info.get("match_type", "Unrelated"))

        is_preferred = skill.lower() in pref_set and skill.lower() not in req_set
        priority_label = "Preferred" if is_preferred else "Required"

        has_evidence = _has_clear_evidence_in_text(
            str(best_match) if best_match else skill, cv_text
        )

        # Classification combines match type, semantic score, and CV context evidence
        if match_type in ("Exact Match", "Synonym Match") or (
            sem_score >= strong_threshold and (has_evidence or sem_score >= 0.78)
        ):
            category = "Strong"
            if match_type == "Exact Match":
                reason = (
                    f"Direct exact match with CV skill '{best_match}'."
                    + (" Supported by practical context in CV." if has_evidence else "")
                )
            elif match_type == "Synonym Match":
                reason = f"Matches known synonym/variant '{best_match}' in CV."
            else:
                reason = f"High semantic alignment ({sem_score:.2f}) with '{best_match}'."
            weight = 1.0

        elif match_type == "Related Skill" or (
            sem_score >= partial_threshold and match_type != "Unrelated"
        ):
            category = "Partial"
            reason = (
                f"Related/partial match ({match_type}, score {sem_score:.2f}) "
                f"with '{best_match}'; needs clearer or fuller coverage."
            )
            weight = 0.5

        else:
            category = "Missing"
            best_display = best_match if best_match else "none"
            reason = (
                f"No sufficient evidence in CV for this {priority_label.lower()} skill "
                f"(closest match: {best_display}, score {sem_score:.2f})."
            )
            weight = 0.0

        if category == "Strong":
            strong.append(skill)
        elif category == "Partial":
            partial.append(skill)
        else:
            missing.append(skill)

        if is_preferred:
            pref_total += 1
            pref_points += weight
        else:
            req_total += 1
            req_points += weight

        details.append(
            {
                "job_skill": skill,
                "priority": priority_label,
                "category": category,
                "match_type": match_type,
                "matched_cv_skill": best_match if best_match else "—",
                "semantic_score": round(sem_score, 3),
                "reason": reason,
            }
        )

    total_points = sum(
        1.0 if d["category"] == "Strong" else (0.5 if d["category"] == "Partial" else 0.0)
        for d in details
    )
    coverage_score = round(total_points / len(job_skills), 4)
    req_coverage = round(req_points / req_total, 4) if req_total > 0 else coverage_score
    pref_coverage = round(pref_points / pref_total, 4) if pref_total > 0 else 0.0

    return {
        "strong": strong,
        "partial": partial,
        "missing": missing,
        "details": details,
        "coverage_score": coverage_score,
        "required_coverage_score": req_coverage,
        "preferred_coverage_score": pref_coverage,
        "has_preferred_section": pref_total > 0,
    }