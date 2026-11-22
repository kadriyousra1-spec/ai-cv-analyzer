import re
from typing import Dict, List, Union
import fitz  # PyMuPDF

from skills_dict import (
    SKILLS_DICTIONARY,
    get_skill_domain_map,
    infer_domain_from_text,
    load_learned_skills,
    register_dynamic_skill,
)


class FileExtractionError(Exception):
    """Raised when a file is empty, corrupted, or has no readable text."""


def read_pdf_text(file_source: Union[str, bytes], file_label: str = "PDF file") -> str:
    """Read text from a PDF path or raw bytes with clear error handling."""
    if not file_source:
        raise FileExtractionError(f"{file_label} is empty.")

    try:
        if isinstance(file_source, bytes):
            doc = fitz.open(stream=file_source, filetype="pdf")
        else:
            doc = fitz.open(file_source)
    except Exception as exc:
        raise FileExtractionError(
            f"Unable to open '{file_label}'. The PDF file may be corrupted or invalid ({exc})."
        ) from exc

    text_parts: List[str] = []
    page_count = len(doc)
    try:
        for page in doc:
            page_text = page.get_text("text") or ""
            if page_text.strip():
                text_parts.append(page_text)
    finally:
        doc.close()

    combined = "\n".join(text_parts).strip()
    if not combined:
        if page_count == 0:
            raise FileExtractionError(f"'{file_label}' contains no pages.")
        raise FileExtractionError(
            f"'{file_label}' has no readable embedded text (it may be empty or a scanned image without OCR)."
        )
    return combined


def read_txt_text(file_source: Union[str, bytes], file_label: str = "TXT file") -> str:
    """Read text from a TXT path or raw bytes with clear error handling."""
    if not file_source:
        raise FileExtractionError(f"{file_label} is empty.")

    try:
        if isinstance(file_source, bytes):
            raw_bytes = file_source
        else:
            with open(file_source, "rb") as f:
                raw_bytes = f.read()
    except Exception as exc:
        raise FileExtractionError(f"Unable to read '{file_label}' ({exc}).") from exc

    if not raw_bytes or not raw_bytes.strip():
        raise FileExtractionError(f"'{file_label}' is empty.")

    decoded: str = ""
    for enc in ("utf-8", "utf-8-sig", "cp1252", "latin-1"):
        try:
            decoded = raw_bytes.decode(enc)
            break
        except UnicodeDecodeError:
            continue

    if not decoded:
        decoded = raw_bytes.decode("utf-8", errors="replace")

    cleaned = decoded.strip()
    if not cleaned:
        raise FileExtractionError(f"'{file_label}' contains only whitespace or unreadable characters.")
    return cleaned


def extract_text_from_upload(uploaded_file) -> str:
    """Read text from a Streamlit uploaded file (.pdf or .txt) with validation."""
    if uploaded_file is None:
        raise FileExtractionError("No file was provided.")

    file_name = getattr(uploaded_file, "name", "uploaded_file")
    lower_name = file_name.lower()

    try:
        raw_bytes = uploaded_file.getvalue()
    except Exception as exc:
        raise FileExtractionError(f"Failed to read uploaded file '{file_name}' ({exc}).") from exc

    if not raw_bytes:
        raise FileExtractionError(f"Uploaded file '{file_name}' is empty (0 bytes).")

    if lower_name.endswith(".pdf"):
        return read_pdf_text(raw_bytes, file_label=file_name)
    if lower_name.endswith(".txt"):
        return read_txt_text(raw_bytes, file_label=file_name)

    raise FileExtractionError(
        f"Unsupported file format for '{file_name}'. Please upload a .pdf or .txt file."
    )


def _normalize_text(text: str) -> str:
    """Normalize text for reliable lexical and dictionary matching."""
    lowered = text.lower()
    cleaned = re.sub(r"[^a-z0-9\+\#\/\-\s]", " ", lowered)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _extract_verified_skills(normalized_text: str) -> List[str]:
    """Extract canonical skills present in the verified multi-domain dictionary."""
    padded = f" {normalized_text} "
    found: List[str] = []

    for canonical_skill, variants in SKILLS_DICTIONARY.items():
        for variant in variants:
            norm_variant = _normalize_text(variant)
            if not norm_variant:
                continue
            pattern = r"(?:^|\s)" + re.escape(norm_variant) + r"(?=$|\s)"
            if re.search(pattern, padded):
                found.append(canonical_skill)
                break
    return found


def _extract_dynamic_candidates(text: str, already_found: List[str], persist_learned: bool = True) -> List[str]:
    """
    Extract dynamic skill/tool/certification candidates directly from text across domains,
    validate context, avoid duplicates, and optionally store them in the expandable local store.
    """
    learned_store = load_learned_skills()
    already_lower = {s.lower() for s in already_found}
    for entry in learned_store.values():
        canon = str(entry.get("canonical", "")).strip()
        if canon and canon.lower() not in already_lower:
            pass

    dynamic_skills: List[str] = []
    domain_hint = infer_domain_from_text(text)

    for raw_line in text.splitlines():
        line = raw_line.strip().lstrip("-*•·–—•▪▸").strip()
        if not line or len(line) > 150:
            continue

        # Handle "Category: item1, item2" lines cleanly
        if ":" in line and len(line.split(":", 1)[0]) < 40:
            line = line.split(":", 1)[1].strip()

        parts = re.split(r"[,;/|]|\s+\band\b\s+|\s+\bor\b\s+", line, flags=re.IGNORECASE)
        for part in parts:
            candidate = re.sub(r"\s+", " ", part).strip(" .:-()[]\"'")
            if not candidate:
                continue

            words = candidate.split()
            if len(words) < 1 or len(words) > 4:
                continue

            if candidate.lower() in already_lower:
                continue

            if persist_learned:
                accepted, info = register_dynamic_skill(
                    candidate_skill=candidate,
                    context_snippet=line,
                    domain=domain_hint,
                    source_label="hybrid_extractor",
                )
                if accepted:
                    canonical_name = str(info.get("skill", candidate)).strip()
                    if canonical_name.lower() not in already_lower and canonical_name not in dynamic_skills:
                        dynamic_skills.append(canonical_name)
                        already_lower.add(canonical_name.lower())
            else:
                if len(words) <= 4 and candidate.lower() not in already_lower:
                    formatted = candidate.title() if candidate.islower() else candidate
                    dynamic_skills.append(formatted)
                    already_lower.add(formatted.lower())

        if len(dynamic_skills) >= 25:
            break

    return dynamic_skills


def extract_skills_with_metadata(
    text: str,
    include_dynamic: bool = True,
    persist_learned: bool = True,
) -> Dict[str, object]:
    """
    Extract verified skills, dynamic skills, combined skills, and domain metadata.
    """
    if not text or not text.strip():
        return {
            "all_skills": [],
            "verified_skills": [],
            "dynamic_skills": [],
            "domain": "General / Multi-Domain",
            "skill_sources": {},
        }

    normalized = _normalize_text(text)
    verified = _extract_verified_skills(normalized)
    dynamic = _extract_dynamic_candidates(text, verified, persist_learned=persist_learned) if include_dynamic else []

    combined = list(dict.fromkeys(verified + dynamic))
    domain_map = get_skill_domain_map()
    inferred_domain = infer_domain_from_text(text)

    skill_sources: Dict[str, Dict[str, str]] = {}
    for s in verified:
        skill_sources[s] = {
            "type": "Verified",
            "domain": domain_map.get(s, inferred_domain),
        }
    for s in dynamic:
        skill_sources[s] = {
            "type": "Dynamic",
            "domain": inferred_domain,
        }

    return {
        "all_skills": combined,
        "verified_skills": verified,
        "dynamic_skills": dynamic,
        "domain": inferred_domain,
        "skill_sources": skill_sources,
    }


def extract_skills_from_text(text: str, include_dynamic: bool = True) -> List[str]:
    """Backward-compatible helper returning extracted skills list."""
    meta = extract_skills_with_metadata(text=text, include_dynamic=include_dynamic, persist_learned=True)
    return meta["all_skills"]  # type: ignore[return-value]


def extract_profile_sections(text: str) -> Dict[str, List[str]]:
    """
    Extract experience highlights, education/qualifications, and certifications
    when present in the text (without fabricating any information).
    """
    experience_items: List[str] = []
    education_items: List[str] = []
    certification_items: List[str] = []

    exp_pattern = re.compile(
        r"\b(\d+\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience(?:\s+in\s+[^\n.;,]+)?)\b",
        re.IGNORECASE,
    )
    edu_pattern = re.compile(
        r"\b((?:bachelor(?:'s)?|master(?:'s)?|m\.?sc\.?|b\.?sc\.?|mba|phd|doctorate|diploma|degree)[^\n.;]{0,70})\b",
        re.IGNORECASE,
    )
    cert_pattern = re.compile(
        r"\b((?:certified|certification|certificate|pmp|aws certified|cfa|cpa|accA|iso\s*\d+)[^\n.;]{0,65})\b",
        re.IGNORECASE,
    )

    for line in text.splitlines():
        clean_line = re.sub(r"\s+", " ", line).strip(" -*•·")
        if not clean_line:
            continue

        for m in exp_pattern.findall(clean_line):
            item = m.strip()
            if item and item not in experience_items:
                experience_items.append(item)

        for m in edu_pattern.findall(clean_line):
            item = m.strip()
            if item and item not in education_items:
                education_items.append(item)

        for m in cert_pattern.findall(clean_line):
            item = m.strip()
            if item and item not in certification_items:
                certification_items.append(item)

    return {
        "experience": experience_items[:8],
        "education": education_items[:8],
        "certifications": certification_items[:8],
    }


def split_required_and_preferred_skills(job_text: str, job_skills: List[str]) -> Dict[str, List[str]]:
    """
    Separate job skills into 'required' and 'preferred' when a job description
    explicitly distinguishes preferred/nice-to-have/bonus requirements.
    """
    if not job_skills:
        return {"required": [], "preferred": []}

    preferred_markers = [
        "preferred", "nice to have", "nice-to-have", "bonus", "plus",
        "optional", "preferred qualifications", "good to have",
    ]

    preferred_lines: List[str] = []
    for line in job_text.splitlines():
        low = line.lower()
        if any(marker in low for marker in preferred_markers):
            preferred_lines.append(low)

    preferred_blob = " ".join(preferred_lines)
    required: List[str] = []
    preferred: List[str] = []

    for skill in job_skills:
        s_low = skill.lower()
        if preferred_blob and re.search(r"(?:^|\W)" + re.escape(s_low) + r"(?:$|\W)", preferred_blob):
            preferred.append(skill)
        else:
            required.append(skill)

    # If no preferred section was detected, treat all as required
    if not preferred:
        return {"required": list(job_skills), "preferred": []}

    return {"required": required, "preferred": preferred}


def extract_job_and_cv_skills(job_text: str, cv_text: str) -> Dict[str, object]:
    """Extract skills and supporting profile/job metadata for both job description and CV."""
    job_meta = extract_skills_with_metadata(job_text, include_dynamic=True, persist_learned=True)
    cv_meta = extract_skills_with_metadata(cv_text, include_dynamic=True, persist_learned=True)

    job_skills: List[str] = job_meta["all_skills"]  # type: ignore[assignment]
    cv_skills: List[str] = cv_meta["all_skills"]  # type: ignore[assignment]

    req_pref = split_required_and_preferred_skills(job_text, job_skills)
    cv_sections = extract_profile_sections(cv_text)
    job_sections = extract_profile_sections(job_text)

    return {
        "job_skills": job_skills,
        "cv_skills": cv_skills,
        "job_verified_skills": job_meta["verified_skills"],
        "job_dynamic_skills": job_meta["dynamic_skills"],
        "cv_verified_skills": cv_meta["verified_skills"],
        "cv_dynamic_skills": cv_meta["dynamic_skills"],
        "job_domain": job_meta["domain"],
        "cv_domain": cv_meta["domain"],
        "skill_sources": {
            "job": job_meta["skill_sources"],
            "cv": cv_meta["skill_sources"],
        },
        "required_skills": req_pref["required"],
        "preferred_skills": req_pref["preferred"],
        "cv_sections": cv_sections,
        "job_sections": job_sections,
    }