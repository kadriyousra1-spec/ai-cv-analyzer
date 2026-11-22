from typing import List, Tuple
import streamlit as st

from classifier import classify_skills
from extractor import (
    FileExtractionError,
    extract_job_and_cv_skills,
    extract_text_from_upload,
)
from similarity import compare_job_and_cv
from ui_components import (
    build_improvement_tips,
    compute_overall_match_score,
    render_academic_comparison_and_charts,
    render_classification_results,
    render_core_metrics,
    render_extracted_skills_and_context,
    render_header,
    render_improvement_tips,
    render_pdf_download_button,
)


def _get_job_text(job_file, job_paste: str) -> str:
    """Retrieve job description text from an uploaded file or pasted text."""
    if job_file is not None:
        return extract_text_from_upload(job_file)
    return (job_paste or "").strip()


def _load_cvs(cv_files) -> List[Tuple[str, str, str]]:
    """
    Read uploaded CVs and return a list of (filename, text, error_message) tuples
    so one unreadable file does not crash the entire batch.
    """
    loaded: List[Tuple[str, str, str]] = []
    if not cv_files:
        return loaded

    for f in cv_files:
        try:
            text = extract_text_from_upload(f)
            loaded.append((f.name, text, ""))
        except FileExtractionError as exc:
            loaded.append((f.name, "", str(exc)))
        except Exception as exc:
            loaded.append((f.name, "", f"Unexpected error reading '{f.name}': {exc}"))
    return loaded


def _render_single_cv_analysis(
    cv_name: str,
    cv_text: str,
    job_text: str,
    strong_th: float,
    partial_th: float,
    key_suffix: str,
) -> None:
    """Run full analysis pipeline and render all UI sections for a single CV."""
    if not cv_text.strip():
        st.warning(f"'{cv_name}' does not contain readable text.")
        return

    with st.spinner(f"Analyzing {cv_name} across skills, TF-IDF, and Sentence Transformers..."):
        skills_data = extract_job_and_cv_skills(job_text, cv_text)
        sim_scores = compare_job_and_cv(job_text, cv_text)
        classification = classify_skills(
            job_skills=skills_data["job_skills"],  # type: ignore[arg-type]
            cv_skills=skills_data["cv_skills"],  # type: ignore[arg-type]
            strong_threshold=strong_th,
            partial_threshold=partial_th,
            required_skills=skills_data.get("required_skills"),  # type: ignore[arg-type]
            preferred_skills=skills_data.get("preferred_skills"),  # type: ignore[arg-type]
            job_text=job_text,
            cv_text=cv_text,
        )

    tfidf_score = float(sim_scores["tfidf_similarity"])
    transformer_score = float(sim_scores["transformer_similarity"])
    coverage_score = float(classification["coverage_score"])  # type: ignore[arg-type]
    overall_score = compute_overall_match_score(
        tfidf_score=tfidf_score,
        transformer_score=transformer_score,
        coverage_score=coverage_score,
    )

    strong_list: List[str] = classification.get("strong", [])  # type: ignore[assignment]
    partial_list: List[str] = classification.get("partial", [])  # type: ignore[assignment]
    missing_list: List[str] = classification.get("missing", [])  # type: ignore[assignment]
    shared_terms: List[str] = sim_scores.get("shared_terms", [])  # type: ignore[assignment]

    st.markdown(f"### 📌 Candidate CV: `{cv_name}`")
    render_core_metrics(
        tfidf_score=tfidf_score,
        transformer_score=transformer_score,
        coverage_score=coverage_score,
        strong_count=len(strong_list),
        partial_count=len(partial_list),
        missing_count=len(missing_list),
    )

    st.divider()
    render_academic_comparison_and_charts(
        tfidf_score=tfidf_score,
        transformer_score=transformer_score,
        coverage_score=coverage_score,
        strong_count=len(strong_list),
        partial_count=len(partial_list),
        missing_count=len(missing_list),
        shared_terms=shared_terms,
    )

    st.divider()
    render_extracted_skills_and_context(skills_data)

    st.divider()
    render_classification_results(classification)

    tips = build_improvement_tips(
        classification=classification,
        skills_data=skills_data,
        tfidf_score=tfidf_score,
        transformer_score=transformer_score,
    )
    st.divider()
    render_improvement_tips(tips)

    st.divider()
    render_pdf_download_button(
        cv_name=cv_name,
        skills_data=skills_data,
        overall_score=overall_score,
        tfidf_score=tfidf_score,
        transformer_score=transformer_score,
        coverage_score=coverage_score,
        classification=classification,
        tips_sections=tips,
        key_suffix=key_suffix,
    )


def main() -> None:
    render_header()

    st.subheader("1️⃣ Job Description & CVs Input")
    col_job, col_cv = st.columns(2)

    with col_job:
        st.markdown(
            """
            <div class="glass-card">
                <div class="upload-zone-header">
                    <span style="font-weight: 700; font-size: 1.05rem; color: #F8FAFC;">💼 Job Description</span>
                    <div class="format-badges">
                        <span>PDF</span><span>TXT</span>
                    </div>
                </div>
                <div style="font-size: 0.85rem; color: #94A3B8; margin-bottom: 0.4rem;">
                    Drag &amp; drop a target role file or paste the job description directly below.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        job_file = st.file_uploader(
            "Upload Job Description (.txt or .pdf)",
            type=["txt", "pdf"],
            key="job_uploader",
        )
        job_paste = st.text_area(
            "Or paste the job description text directly (optional)",
            height=140,
            placeholder="Paste a job description from any domain (IT, Oil & Gas, Finance, Healthcare, Marketing, HR...)",
        )

    with col_cv:
        st.markdown(
            """
            <div class="glass-card">
                <div class="upload-zone-header">
                    <span style="font-weight: 700; font-size: 1.05rem; color: #F8FAFC;">📄 Candidate CVs (Batch or Single)</span>
                    <div class="format-badges">
                        <span>PDF</span><span>TXT</span>
                    </div>
                </div>
                <div style="font-size: 0.85rem; color: #94A3B8; margin-bottom: 0.4rem;">
                    Drag &amp; drop one or multiple CVs to inspect and compare side-by-side in tabs.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        cv_files = st.file_uploader(
            "Upload one or more CVs (.pdf or .txt)",
            type=["pdf", "txt"],
            accept_multiple_files=True,
            key="cv_uploader",
        )
        st.caption(
            "Supports single CV analysis or multi-CV comparison tabs (e.g., CV1.pdf, CV2.pdf, CV3.pdf)."
        )

    with st.expander("⚙️ Semantic Classification Thresholds (Optional)"):
        c_th1, c_th2 = st.columns(2)
        with c_th1:
            strong_th = st.slider(
                "Strong Match Threshold",
                min_value=0.55,
                max_value=0.90,
                value=0.72,
                step=0.01,
            )
        with c_th2:
            partial_th = st.slider(
                "Partial Match Threshold",
                min_value=0.25,
                max_value=0.65,
                value=0.45,
                step=0.01,
            )

    st.markdown("<div style='height: 0.35rem;'></div>", unsafe_allow_html=True)
    analyze_clicked = st.button(
        "🚀 Analyze & Compare CVs",
        type="primary",
        use_container_width=True,
    )

    if not analyze_clicked:
        return

    try:
        job_text = _get_job_text(job_file, job_paste)
    except FileExtractionError as exc:
        st.error(f"Job Description File Issue: {exc}")
        return
    except Exception as exc:
        st.error(f"Error reading job description: {exc}")
        return

    if not job_text:
        st.warning("Please upload a job description file (.txt or .pdf) or paste its text first.")
        return

    cvs = _load_cvs(cv_files)
    if not cvs:
        st.warning("Please upload at least one CV (.pdf or .txt) to run the analysis.")
        return

    st.divider()
    st.subheader("2️⃣ Analysis, Comparison & Improvement Dashboard")

    if len(cvs) == 1:
        cv_name, cv_text, err_msg = cvs[0]
        if err_msg:
            st.error(err_msg)
            return
        _render_single_cv_analysis(
            cv_name=cv_name,
            cv_text=cv_text,
            job_text=job_text,
            strong_th=strong_th,
            partial_th=partial_th,
            key_suffix="single_0",
        )
    else:
        tabs = st.tabs([name for name, _, _ in cvs])
        for idx, (tab, (cv_name, cv_text, err_msg)) in enumerate(zip(tabs, cvs)):
            with tab:
                if err_msg:
                    st.error(err_msg)
                    continue
                _render_single_cv_analysis(
                    cv_name=cv_name,
                    cv_text=cv_text,
                    job_text=job_text,
                    strong_th=strong_th,
                    partial_th=partial_th,
                    key_suffix=f"tab_{idx}",
                )


if __name__ == "__main__":
    main()