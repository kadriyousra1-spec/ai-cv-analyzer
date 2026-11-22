from functools import lru_cache
import re
from typing import Dict, List, Optional, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from skills_dict import SKILLS_DICTIONARY, get_skill_domain_map, infer_domain_from_text


@lru_cache(maxsize=1)
def get_embedding_model(model_name: str = "all-MiniLM-L6-v2") -> SentenceTransformer:
    """Load Sentence Transformers model once locally and cache it."""
    return SentenceTransformer(model_name)


def _clean_for_tfidf(text: str) -> str:
    """Clean and normalize text for lexical TF-IDF comparison."""
    lowered = (text or "").lower()
    cleaned = re.sub(r"[^a-z0-9\+\#\/\-\s]", " ", lowered)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def compute_tfidf_similarity(job_text: str, cv_text: str) -> float:
    """Approach A: Lexical similarity using TF-IDF (1-2 n-grams) + Cosine Similarity."""
    clean_job = _clean_for_tfidf(job_text)
    clean_cv = _clean_for_tfidf(cv_text)
    if not clean_job or not clean_cv:
        return 0.0

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        sublinear_tf=True,
    )
    tfidf_matrix = vectorizer.fit_transform([clean_job, clean_cv])
    score = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    return float(np.clip(score, 0.0, 1.0))


def get_top_tfidf_terms(job_text: str, cv_text: str, top_n: int = 8) -> List[str]:
    """Extract top shared lexical terms/n-grams contributing to TF-IDF overlap."""
    clean_job = _clean_for_tfidf(job_text)
    clean_cv = _clean_for_tfidf(cv_text)
    if not clean_job or not clean_cv:
        return []

    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
        )
        matrix = vectorizer.fit_transform([clean_job, clean_cv])
        terms = vectorizer.get_feature_names_out()
        job_vec = matrix[0].toarray()[0]
        cv_vec = matrix[1].toarray()[0]
        shared_weights = np.minimum(job_vec, cv_vec)
        top_indices = np.argsort(shared_weights)[::-1]

        shared: List[str] = []
        for idx in top_indices:
            if shared_weights[idx] > 0:
                term = str(terms[idx]).strip()
                if term and term not in shared:
                    shared.append(term)
            if len(shared) >= top_n:
                break
        return shared
    except Exception:
        return []


def compute_transformer_similarity(
    job_text: str, cv_text: str, model_name: str = "all-MiniLM-L6-v2"
) -> float:
    """
    Approach B: Semantic similarity using Sentence Transformers + Cosine Similarity,
    with domain-context awareness so unrelated domains are not inflated.
    """
    if not (job_text or "").strip() or not (cv_text or "").strip():
        return 0.0

    model = get_embedding_model(model_name)
    # Truncate overly long texts gently to keep local CPU/GPU inference fast
    clipped_job = job_text[:4000]
    clipped_cv = cv_text[:4000]

    embeddings = model.encode([clipped_job, clipped_cv], normalize_embeddings=True)
    raw_score = float(np.dot(embeddings[0], embeddings[1]))
    raw_score = float(np.clip(raw_score, 0.0, 1.0))

    job_domain = infer_domain_from_text(job_text)
    cv_domain = infer_domain_from_text(cv_text)

    # Apply mild context adjustment when domains clearly diverge without overlapping core domain
    if (
        job_domain != "General / Multi-Domain"
        and cv_domain != "General / Multi-Domain"
        and job_domain != cv_domain
    ):
        raw_score *= 0.85

    return float(np.clip(raw_score, 0.0, 1.0))


def _are_synonyms_or_same_canonical(skill_a: str, skill_b: str) -> bool:
    """Check if two skill labels share the same canonical skill or variant list."""
    a_low = (skill_a or "").strip().lower()
    b_low = (skill_b or "").strip().lower()
    if not a_low or not b_low:
        return False
    if a_low == b_low:
        return True

    for canonical, variants in SKILLS_DICTIONARY.items():
        group = {canonical.lower()} | {v.lower() for v in variants}
        if a_low in group and b_low in group:
            return True
    return False


def categorize_match_type(
    job_skill: str,
    cv_skill: Optional[str],
    semantic_score: float,
    job_context: str = "",
    cv_context: str = "",
) -> Tuple[str, float]:
    """
    Classify relationship between a job skill and best CV skill into:
    - Exact Match
    - Synonym Match
    - Semantic Match
    - Related Skill
    - Unrelated
    Returns (match_type, context_adjusted_score).
    """
    if not cv_skill:
        return "Unrelated", 0.0

    j_low = job_skill.strip().lower()
    c_low = cv_skill.strip().lower()

    # Context check: if a skill is only weakly mentioned in context, adjust slightly
    adjusted_score = float(np.clip(semantic_score, 0.0, 1.0))
    domain_map = get_skill_domain_map()
    j_dom = domain_map.get(job_skill)
    c_dom = domain_map.get(cv_skill)
    if j_dom and c_dom and j_dom != c_dom and adjusted_score < 0.78:
        adjusted_score *= 0.90

    if j_low == c_low:
        return "Exact Match", 1.0

    if _are_synonyms_or_same_canonical(job_skill, cv_skill):
        return "Synonym Match", max(adjusted_score, 0.90)

    if adjusted_score >= 0.72:
        return "Semantic Match", round(adjusted_score, 3)

    if adjusted_score >= 0.45:
        return "Related Skill", round(adjusted_score, 3)

    return "Unrelated", round(adjusted_score, 3)


def compute_skill_semantic_matrix(
    job_skills: List[str],
    cv_skills: List[str],
    model_name: str = "all-MiniLM-L6-v2",
    job_text: str = "",
    cv_text: str = "",
) -> Dict[str, Dict[str, object]]:
    """
    Compute best semantic match, score, and match_type for each job skill against CV skills.
    """
    if not job_skills:
        return {}
    if not cv_skills:
        return {
            skill: {
                "best_match": None,
                "semantic_score": 0.0,
                "match_type": "Unrelated",
            }
            for skill in job_skills
        }

    model = get_embedding_model(model_name)
    job_emb = model.encode(job_skills, normalize_embeddings=True)
    cv_emb = model.encode(cv_skills, normalize_embeddings=True)
    sim_matrix = np.matmul(job_emb, cv_emb.T)

    results: Dict[str, Dict[str, object]] = {}
    for i, j_skill in enumerate(job_skills):
        best_idx = int(np.argmax(sim_matrix[i]))
        best_cv_skill = cv_skills[best_idx]
        raw_sem = float(np.clip(sim_matrix[i][best_idx], 0.0, 1.0))

        match_type, final_score = categorize_match_type(
            job_skill=j_skill,
            cv_skill=best_cv_skill,
            semantic_score=raw_sem,
            job_context=job_text,
            cv_context=cv_text,
        )

        results[j_skill] = {
            "best_match": best_cv_skill,
            "semantic_score": round(float(final_score), 3),
            "match_type": match_type,
        }

    return results


def compare_job_and_cv(job_text: str, cv_text: str) -> Dict[str, object]:
    """Return TF-IDF and Sentence Transformers similarity scores plus shared lexical terms."""
    tfidf_score = compute_tfidf_similarity(job_text, cv_text)
    transformer_score = compute_transformer_similarity(job_text, cv_text)
    shared_terms = get_top_tfidf_terms(job_text, cv_text, top_n=8)
    return {
        "tfidf_similarity": tfidf_score,
        "transformer_similarity": transformer_score,
        "shared_terms": shared_terms,
    }