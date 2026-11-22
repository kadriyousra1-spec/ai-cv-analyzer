import json
import os
import re
from typing import Dict, List, Optional, Tuple

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LEARNED_SKILLS_FILE = os.path.join(BASE_DIR, "learned_skills.json")

# Organized multi-domain reference dictionary:
# Domain -> Canonical Skill -> List of synonyms, abbreviations, and variants
DOMAIN_SKILLS_DICTIONARY: Dict[str, Dict[str, List[str]]] = {
    "IT & Software Engineering": {
        "Python": ["python", "python3", "py"],
        "SQL": ["sql", "mysql", "postgresql", "postgres", "sqlite", "t-sql", "pl/sql"],
        "Machine Learning": ["machine learning", "ml", "supervised learning", "unsupervised learning"],
        "Deep Learning": ["deep learning", "dl", "neural networks", "cnn", "rnn", "transformers"],
        "NLP": ["nlp", "natural language processing", "text mining", "text classification"],
        "Scikit-Learn": ["scikit-learn", "scikit learn", "sklearn"],
        "PyTorch": ["pytorch", "torch"],
        "TensorFlow": ["tensorflow", "tf", "keras"],
        "Pandas": ["pandas"],
        "NumPy": ["numpy"],
        "Data Preprocessing": ["data preprocessing", "data cleaning", "data wrangling", "data preparation"],
        "Feature Engineering": ["feature engineering", "feature selection", "feature extraction"],
        "Data Pipelines": ["data pipelines", "etl", "data pipeline", "automated data pipelines"],
        "Model Evaluation": ["model evaluation", "evaluation metrics", "cross validation", "model validation"],
        "Git": ["git", "github", "gitlab", "version control"],
        "Docker": ["docker", "containerization", "containers"],
        "REST APIs": ["rest api", "rest apis", "restful api", "fastapi", "flask"],
        "Cloud Deployment": ["cloud deployment", "aws", "azure", "gcp", "google cloud", "mlops"],
        "Software Architecture": ["software architecture", "system design", "microservices", "design patterns"],
        "Data Visualization": ["data visualization", "power bi", "tableau", "matplotlib", "seaborn"],
    },
    "Oil & Gas Engineering": {
        "Reservoir Engineering": ["reservoir engineering", "reservoir simulation", "reservoir modeling"],
        "Drilling Operations": ["drilling operations", "drilling engineering", "directional drilling", "well control"],
        "Production Optimization": ["production optimization", "artificial lift", "well testing", "nodal analysis"],
        "HSE & Process Safety": ["hse", "health safety and environment", "process safety", "hazop", "ppe"],
        "Petrophysics": ["petrophysics", "well logging", "core analysis", "formation evaluation"],
        "Surface Facilities": ["surface facilities", "oil and gas processing", "separators", "compressors", "pipelines"],
    },
    "Accounting & Finance": {
        "Financial Reporting": ["financial reporting", "financial statements", "balance sheet", "income statement", "cash flow"],
        "Financial Auditing": ["financial auditing", "external audit", "internal audit", "auditing"],
        "Accounting": ["accounting", "bookkeeping", "general ledger", "accounts payable", "accounts receivable", "reconciliations"],
        "Budgeting & Forecasting": ["budgeting", "forecasting", "budget forecasting", "financial planning", "fp&a"],
        "Tax Compliance": ["tax compliance", "taxation", "tax filing", "vat", "tax filings"],
        "Cost Accounting": ["cost accounting", "variance analysis", "cost control"],
        "ERP & Accounting Tools": ["excel", "microsoft excel", "sage", "quickbooks", "sap", "erp"],
    },
    "Healthcare & Medicine": {
        "Clinical Assessment": ["clinical assessment", "patient assessment", "triage", "patient care"],
        "Diagnostics": ["diagnostics", "clinical diagnosis", "medical imaging", "lab interpretation"],
        "Electronic Health Records": ["ehr", "emr", "electronic health records", "medical records"],
        "Infection Control": ["infection control", "sterilization", "patient safety", "clinical protocols"],
        "Pharmacology & Medication": ["pharmacology", "medication management", "dosage calculation", "pharmacovigilance"],
    },
    "Marketing": {
        "Digital Marketing": ["digital marketing", "online marketing", "paid media", "performance marketing"],
        "SEO & SEM": ["seo", "sem", "search engine optimization", "search engine marketing", "ppc"],
        "Content Strategy": ["content strategy", "content marketing", "copywriting", "editorial calendar"],
        "Campaign Analytics": ["campaign analytics", "google analytics", "conversion rate", "roi tracking", "marketing analytics"],
        "Brand Management": ["brand management", "branding", "brand positioning", "brand identity"],
        "Social Media Marketing": ["social media marketing", "social media", "community management"],
    },
    "Human Resources": {
        "Talent Acquisition": ["talent acquisition", "recruitment", "recruiting", "sourcing", "hiring", "interviewing"],
        "Employee Relations": ["employee relations", "conflict resolution", "engagement", "retention"],
        "Performance Management": ["performance management", "kpi", "appraisals", "performance reviews"],
        "HRIS & Payroll": ["hris", "payroll", "compensation and benefits", "hr systems"],
        "Learning & Development": ["learning and development", "training", "onboarding", "upskilling"],
    },
    "General Engineering": {
        "CAD & 3D Modeling": ["cad", "autocad", "solidworks", "3d modeling", "catia"],
        "Project Management": ["project management", "agile", "scrum", "pmp", "gantt", "milestone tracking"],
        "Quality Assurance": ["quality assurance", "qa", "qc", "quality control", "iso", "root cause analysis"],
        "Process Improvement": ["process improvement", "lean", "six sigma", "kaizen", "continuous improvement"],
        "Technical Documentation": ["technical documentation", "specifications", "engineering drawings", "sop"],
    },
    "Education & Training": {
        "Curriculum Design": ["curriculum design", "instructional design", "lesson planning", "syllabus"],
        "Classroom Management": ["classroom management", "student engagement", "differentiated instruction"],
        "Assessment & Evaluation": ["assessment", "rubrics", "student evaluation", "learning outcomes"],
        "E-Learning & EdTech": ["e-learning", "lms", "moodle", "canvas", "educational technology"],
    },
    "Management & Operations": {
        "Operations Management": ["operations management", "supply chain", "logistics", "inventory management"],
        "Strategic Planning": ["strategic planning", "business strategy", "okr", "roadmap"],
        "Stakeholder Management": ["stakeholder management", "cross-functional", "vendor management", "client relations"],
        "Risk Management": ["risk management", "mitigation", "compliance", "governance"],
    },
    "Legal & Compliance": {
        "Contract Review": ["contract review", "contracts", "contract negotiation", "legal drafting"],
        "Regulatory Compliance": ["regulatory compliance", "compliance", "policy enforcement", "gdpr"],
        "Legal Research": ["legal research", "case analysis", "due diligence", "statutory research"],
    },
    "Sales & Customer Service": {
        "CRM & Pipeline Management": ["crm", "salesforce", "hubspot", "lead generation", "sales pipeline"],
        "Account Management": ["account management", "key accounts", "client retention", "upselling", "cross-selling"],
        "Customer Support": ["customer support", "customer service", "helpdesk", "ticketing", "sla"],
        "Negotiation & Closing": ["negotiation", "deal closing", " consultative selling", "b2b sales"],
    },
    "Core & Soft Skills": {
        "Communication": ["communication", "presentation", "stakeholder communication", "reporting"],
        "Problem Solving": ["problem solving", "analytical thinking", "critical thinking", "troubleshooting"],
        "Leadership & Teamwork": ["leadership", "team leadership", "collaboration", "teamwork", "mentoring"],
        "Time Management": ["time management", "prioritization", "multitasking", "adaptability"],
    },
}


def build_flat_skills_dictionary() -> Dict[str, List[str]]:
    """Build a flat mapping of canonical skill -> variants across all domains."""
    flat: Dict[str, List[str]] = {}
    for _, domain_skills in DOMAIN_SKILLS_DICTIONARY.items():
        for skill_name, variants in domain_skills.items():
            if skill_name not in flat:
                flat[skill_name] = list(dict.fromkeys([skill_name.lower()] + [v.lower() for v in variants]))
            else:
                merged = list(dict.fromkeys(flat[skill_name] + [v.lower() for v in variants]))
                flat[skill_name] = merged
    return flat


SKILLS_DICTIONARY: Dict[str, List[str]] = build_flat_skills_dictionary()


def get_skill_domain_map() -> Dict[str, str]:
    """Return mapping of canonical skill name -> primary domain."""
    mapping: Dict[str, str] = {}
    for domain, skills in DOMAIN_SKILLS_DICTIONARY.items():
        for skill_name in skills:
            mapping.setdefault(skill_name, domain)
    return mapping


def infer_domain_from_text(text: str) -> str:
    """Infer the most likely domain from text based on domain skill hits."""
    if not text or not text.strip():
        return "General / Multi-Domain"
    lowered = text.lower()
    scores: Dict[str, int] = {}
    for domain, skills in DOMAIN_SKILLS_DICTIONARY.items():
        if domain == "Core & Soft Skills":
            continue
        hits = 0
        for _, variants in skills.items():
            if any(re.search(r"(?:^|\W)" + re.escape(v.lower()) + r"(?:$|\W)", lowered) for v in variants):
                hits += 1
        scores[domain] = hits

    best_domain = max(scores, key=lambda k: scores[k], default="General / Multi-Domain")
    return best_domain if scores.get(best_domain, 0) > 0 else "General / Multi-Domain"


def _normalize_key(name: str) -> str:
    cleaned = re.sub(r"[^a-z0-9\+\#\/\-\s]", " ", name.lower())
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def load_learned_skills() -> Dict[str, Dict[str, object]]:
    """Load dynamically discovered skills stored locally."""
    if not os.path.exists(LEARNED_SKILLS_FILE):
        return {}
    try:
        with open(LEARNED_SKILLS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_learned_skills(learned_data: Dict[str, Dict[str, object]]) -> None:
    """Persist dynamically discovered skills locally."""
    try:
        with open(LEARNED_SKILLS_FILE, "w", encoding="utf-8") as f:
            json.dump(learned_data, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


def is_context_valid_for_skill(candidate: str, context_snippet: str) -> Tuple[bool, str]:
    """
    Validate context before accepting a dynamic skill candidate.
    Avoids noisy headings, generic filler words, or ungrounded phrases.
    """
    norm_cand = _normalize_key(candidate)
    if not norm_cand or len(norm_cand) < 2 or len(norm_cand) > 45:
        return False, "Invalid length or empty candidate"

    words = norm_cand.split()
    if len(words) > 4:
        return False, "Too many words for a concise skill term"

    blocked_exact = {
        "experience", "experiences", "work experience", "education", "summary",
        "objective", "profile", "skills", "soft skills", "hard skills",
        "responsibilities", "requirements", "qualifications", "certifications",
        "projects", "languages", "references", "contact", "phone", "email",
        "linkedin", "github", "address", "curriculum vitae", "resume", "cv",
        "years of experience", "strong experience", "hands on experience",
        "familiarity with", "knowledge of", "ability to", "responsible for",
        "bachelor", "master", "phd", "degree", "university", "college",
    }
    if norm_cand in blocked_exact:
        return False, "Generic section or filler phrase"

    if re.fullmatch(r"[\d\W_]+", norm_cand):
        return False, "Numeric or punctuation only"

    # Check if already known in verified dictionary (canonical or variant)
    for canonical, variants in SKILLS_DICTIONARY.items():
        if _normalize_key(canonical) == norm_cand:
            return False, f"Already in verified dictionary ({canonical})"
        for v in variants:
            if _normalize_key(v) == norm_cand:
                return False, f"Synonym/variant of verified skill ({canonical})"

    # Ensure context snippet shows professional/technical/domain grounding
    snippet_lower = (context_snippet or "").lower()
    context_cues = [
        "experience", "proficient", "skilled", "expertise", "knowledge",
        "developed", "managed", "built", "analyzed", "designed", "implemented",
        "certified", "certification", "tools", "technologies", "skills",
        "requirements", "responsibilities", "using", "with", "in",
    ]
    has_cue = any(re.search(r"(?:^|\W)" + re.escape(cue) + r"(?:$|\W)", snippet_lower) for cue in context_cues)
    if not has_cue and len(words) == 1:
        return False, "Single word lacks clear skill context"

    return True, "Contextually valid dynamic skill candidate"


def register_dynamic_skill(
    candidate_skill: str,
    context_snippet: str = "",
    domain: Optional[str] = None,
    source_label: str = "dynamic_extraction",
) -> Tuple[bool, Dict[str, object]]:
    """
    Validate and register a newly discovered skill in the local expandable store
    without duplicating existing canonical or synonym skills.
    """
    valid, reason = is_context_valid_for_skill(candidate_skill, context_snippet)
    if not valid:
        return False, {"reason": reason}

    norm_key = _normalize_key(candidate_skill)
    learned = load_learned_skills()

    # Check against already learned skills (by normalized key or aliases)
    for existing_key, entry in learned.items():
        aliases = [ _normalize_key(a) for a in entry.get("aliases", []) ]  # type: ignore[list-item]
        if existing_key == norm_key or norm_key in aliases:
            entry["count"] = int(entry.get("count", 1)) + 1
            save_learned_skills(learned)
            return True, {
                "skill": entry.get("canonical", candidate_skill.strip()),
                "status": "Dynamic",
                "domain": entry.get("domain", domain or "General / Multi-Domain"),
                "count": entry["count"],
                "reason": "Reinforced existing dynamic skill",
            }

    formatted_skill = (
        candidate_skill.strip().upper()
        if len(candidate_skill.strip()) <= 4 and candidate_skill.strip().isalpha()
        else candidate_skill.strip().title()
        if candidate_skill.strip().islower()
        else candidate_skill.strip()
    )
    resolved_domain = domain or infer_domain_from_text(context_snippet or formatted_skill)

    record: Dict[str, object] = {
        "canonical": formatted_skill,
        "status": "Dynamic",
        "domain": resolved_domain,
        "aliases": [norm_key],
        "source": source_label,
        "count": 1,
        "reason": reason,
    }
    learned[norm_key] = record
    save_learned_skills(learned)
    return True, record