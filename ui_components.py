import re
from typing import Dict, List, Optional, Tuple
import pandas as pd
import streamlit as st

try:
    from fpdf import FPDF  # type: ignore[import-not-found]
    FPDF_AVAILABLE = True
except Exception:
    FPDF = None  # type: ignore[assignment]
    FPDF_AVAILABLE = False

try:
    import plotly.graph_objects as go  # type: ignore[import-not-found]
    PLOTLY_AVAILABLE = True
except Exception:
    go = None  # type: ignore[assignment]
    PLOTLY_AVAILABLE = False


def _latin_safe(text: str) -> str:
    """Ensure strings contain only Latin-1 safe printable characters for FPDF core fonts."""
    cleaned = re.sub(r"[^\x20-\x7E\n\r\t]", "-", str(text or ""))
    tokens: List[str] = []
    for token in cleaned.split(" "):
        if len(token) > 45:
            chunks = [token[i : i + 45] for i in range(0, len(token), 45)]
            tokens.append(" ".join(chunks))
        else:
            tokens.append(token)
    return " ".join(tokens)


def _ai_header_media_html() -> str:
    """
    Custom futuristic AI CV & Semantic Matching illustration designed specifically
    for the Multi-Domain AI CV Analyzer project header.
    """
    return (
        '<div style="flex-shrink:0;width:154px;height:102px;border-radius:16px;'
        'overflow:hidden;border:1px solid rgba(125,211,252,0.45);'
        'background:radial-gradient(circle at 25% 25%, rgba(56,189,248,0.22), rgba(15,23,42,0.92) 72%);'
        'box-shadow:0 0 24px rgba(56,189,248,0.24), inset 0 0 18px rgba(168,85,247,0.14);">'
        '<svg width="154" height="102" viewBox="0 0 154 102" fill="none" xmlns="http://www.w3.org/2000/svg">'
        "<defs>"
        '<linearGradient id="cvDocGrad" x1="16" y1="14" x2="66" y2="86" gradientUnits="userSpaceOnUse">'
        '<stop offset="0%" stop-color="#0F172A" stop-opacity="0.96"/>'
        '<stop offset="100%" stop-color="#1E1B4B" stop-opacity="0.92"/>'
        "</linearGradient>"
        '<linearGradient id="neonBridge" x1="56" y1="36" x2="112" y2="68" gradientUnits="userSpaceOnUse">'
        '<stop offset="0%" stop-color="#38BDF8"/>'
        '<stop offset="55%" stop-color="#818CF8"/>'
        '<stop offset="100%" stop-color="#C084FC"/>'
        "</linearGradient>"
        '<linearGradient id="aiCoreGrad" x1="92" y1="18" x2="138" y2="84" gradientUnits="userSpaceOnUse">'
        '<stop offset="0%" stop-color="#7DD3FC"/>'
        '<stop offset="50%" stop-color="#A855F7"/>'
        '<stop offset="100%" stop-color="#38BDF8"/>'
        "</linearGradient>"
        "</defs>"
        # Ambient grid & glow rings
        '<circle cx="114" cy="51" r="32" fill="url(#neonBridge)" fill-opacity="0.11"/>'
        '<circle cx="114" cy="51" r="23" stroke="url(#aiCoreGrad)" stroke-width="1.2" stroke-dasharray="3 3" stroke-opacity="0.7"/>'
        # CV / Resume document card on the left
        '<rect x="16" y="15" width="48" height="72" rx="8" fill="url(#cvDocGrad)" stroke="#38BDF8" stroke-width="1.6"/>'
        '<circle cx="29" cy="28" r="5.5" fill="rgba(56,189,248,0.22)" stroke="#7DD3FC" stroke-width="1.4"/>'
        '<line x1="38" y1="26" x2="56" y2="26" stroke="#E0F2FE" stroke-width="2.2" stroke-linecap="round"/>'
        '<line x1="38" y1="32" x2="51" y2="32" stroke="#7DD3FC" stroke-width="1.6" stroke-linecap="round"/>'
        '<line x1="23" y1="45" x2="56" y2="45" stroke="#93C5FD" stroke-width="1.7" stroke-linecap="round"/>'
        '<line x1="23" y1="53" x2="52" y2="53" stroke="#A5B4FC" stroke-width="1.7" stroke-linecap="round"/>'
        '<rect x="23" y="61" width="16" height="7" rx="3.5" fill="rgba(52,211,153,0.2)" stroke="#34D399" stroke-width="1.1"/>'
        '<rect x="42" y="61" width="14" height="7" rx="3.5" fill="rgba(192,132,252,0.2)" stroke="#C084FC" stroke-width="1.1"/>'
        '<line x1="23" y1="76" x2="46" y2="76" stroke="#64748B" stroke-width="1.6" stroke-linecap="round"/>'
        # Matching & vector connection paths
        '<path d="M64 34C76 34 80 41 91 41" stroke="url(#neonBridge)" stroke-width="2" stroke-linecap="round"/>'
        '<path d="M64 51C77 51 79 51 91 51" stroke="url(#neonBridge)" stroke-width="2" stroke-linecap="round"/>'
        '<path d="M64 66C76 66 80 61 91 61" stroke="url(#neonBridge)" stroke-width="2" stroke-linecap="round"/>'
        '<circle cx="77" cy="37" r="2.2" fill="#38BDF8"/>'
        '<circle cx="79" cy="51" r="2.4" fill="#A855F7"/>'
        '<circle cx="77" cy="63" r="2.2" fill="#34D399"/>'
        # Neural / Semantic Intelligence hub on the right
        '<polygon points="114,31 131,41 131,61 114,71 97,61 97,41" fill="rgba(15,23,42,0.88)" stroke="url(#aiCoreGrad)" stroke-width="1.7"/>'
        '<circle cx="114" cy="51" r="6.5" fill="rgba(56,189,248,0.25)" stroke="#F8FAFC" stroke-width="1.5"/>'
        '<circle cx="114" cy="51" r="2.6" fill="#38BDF8"/>'
        '<circle cx="114" cy="31" r="2.4" fill="#7DD3FC"/>'
        '<circle cx="131" cy="41" r="2.4" fill="#C084FC"/>'
        '<circle cx="131" cy="61" r="2.4" fill="#38BDF8"/>'
        '<circle cx="114" cy="71" r="2.4" fill="#34D399"/>'
        '<circle cx="97" cy="61" r="2.4" fill="#C084FC"/>'
        '<circle cx="97" cy="41" r="2.4" fill="#7DD3FC"/>'
        '<line x1="114" y1="31" x2="114" y2="44.5" stroke="#7DD3FC" stroke-width="1.1" stroke-opacity="0.75"/>'
        '<line x1="131" y1="41" x2="119.5" y2="47.5" stroke="#C084FC" stroke-width="1.1" stroke-opacity="0.75"/>'
        '<line x1="131" y1="61" x2="119.5" y2="54.5" stroke="#38BDF8" stroke-width="1.1" stroke-opacity="0.75"/>'
        '<line x1="114" y1="71" x2="114" y2="57.5" stroke="#34D399" stroke-width="1.1" stroke-opacity="0.75"/>'
        '<line x1="97" y1="61" x2="108.5" y2="54.5" stroke="#C084FC" stroke-width="1.1" stroke-opacity="0.75"/>'
        '<line x1="97" y1="41" x2="108.5" y2="47.5" stroke="#7DD3FC" stroke-width="1.1" stroke-opacity="0.75"/>'
        "</svg>"
        "</div>"
    )


def _analytics_mini_svg() -> str:
    """Compact digital analytics illustration for visual analytics section."""
    return (
        '<svg width="42" height="42" viewBox="0 0 42 42" fill="none" xmlns="http://www.w3.org/2000/svg">'
        '<rect x="3" y="3" width="36" height="36" rx="10" fill="#0F172A" stroke="#38BDF8" stroke-opacity="0.55"/>'
        '<path d="M10 27L17 19L23 23L32 13" stroke="#38BDF8" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="17" cy="19" r="2.5" fill="#A855F7"/>'
        '<circle cx="23" cy="23" r="2.5" fill="#38BDF8"/>'
        '<circle cx="32" cy="13" r="2.8" fill="#22D3EE"/>'
        "</svg>"
    )


def _score_tier_palette(pct: float) -> Tuple[str, str, str, str]:
    """
    Return (main_color, glow_color, badge_label, bg_tint) based on final score percentage:
    - High / Strong (>= 70%): Glowing Green
    - Medium / Partial (40% - 69.9%): Glowing Orange
    - Low / Weak (< 40%): Glowing Red
    """
    if pct >= 70.0:
        return (
            "#34D399",
            "rgba(16, 185, 129, 0.55)",
            "STRONG ALIGNMENT",
            "rgba(16, 185, 129, 0.14)",
        )
    if pct >= 40.0:
        return (
            "#FBBF24",
            "rgba(245, 158, 11, 0.55)",
            "MODERATE ALIGNMENT",
            "rgba(245, 158, 11, 0.14)",
        )
    return (
        "#FB7185",
        "rgba(244, 63, 94, 0.55)",
        "LOW ALIGNMENT",
        "rgba(244, 63, 94, 0.14)",
    )


def _radial_progress_svg(pct: float) -> str:
    """Render a glowing circular progress ring reflecting the final Skill Coverage Score."""
    clamped = max(0.0, min(100.0, float(pct)))
    stroke_color, glow_rgba, _, _ = _score_tier_palette(clamped)
    radius = 52
    circumference = 2 * 3.14159265 * radius
    dash_offset = circumference * (1.0 - clamped / 100.0)

    return (
        '<div style="display:flex;align-items:center;justify-content:center;'
        f'filter:drop-shadow(0 0 14px {glow_rgba});">'
        '<svg width="132" height="132" viewBox="0 0 132 132">'
        '<circle cx="66" cy="66" r="52" fill="rgba(9, 15, 32, 0.72)" '
        'stroke="rgba(148, 163, 184, 0.20)" stroke-width="11"/>'
        '<circle cx="66" cy="66" r="52" fill="none" '
        f'stroke="{stroke_color}" stroke-width="11" stroke-linecap="round" '
        f'stroke-dasharray="{circumference:.2f}" stroke-dashoffset="{dash_offset:.2f}" '
        'transform="rotate(-90 66 66)"/>'
        f'<text x="66" y="62" text-anchor="middle" fill="#F8FAFC" '
        'font-size="22" font-weight="800" font-family="Plus Jakarta Sans, sans-serif">'
        f"{clamped:.1f}%</text>"
        '<text x="66" y="81" text-anchor="middle" fill="#CBD5E1" '
        'font-size="10" font-weight="700" letter-spacing="0.06em" '
        'font-family="Plus Jakarta Sans, sans-serif">COVERAGE</text>'
        "</svg>"
        "</div>"
    )


def inject_saas_theme() -> None:
    """Inject a cohesive dark-navy futuristic AI SaaS visual theme using Streamlit + CSS."""
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

            html, body, [data-testid="stAppViewContainer"] {
                font-family: 'Plus Jakarta Sans', sans-serif;
                background:
                    radial-gradient(circle at 12% 10%, rgba(56, 189, 248, 0.14), transparent 36%),
                    radial-gradient(circle at 88% 14%, rgba(168, 85, 247, 0.15), transparent 38%),
                    radial-gradient(circle at 50% 90%, rgba(37, 99, 235, 0.12), transparent 45%),
                    linear-gradient(180deg, #050914 0%, #070E1F 52%, #050914 100%);
                color: #F1F5F9;
            }

            [data-testid="stHeader"] {
                background: rgba(5, 9, 20, 0.55);
                backdrop-filter: blur(12px);
            }

            .saas-hero {
                display: flex;
                align-items: center;
                justify-content: flex-start;
                gap: 1.35rem;
                padding: 1.45rem 1.7rem;
                border-radius: 18px;
                background: linear-gradient(135deg, rgba(15, 23, 42, 0.78), rgba(30, 27, 75, 0.62));
                backdrop-filter: blur(14px);
                border: 1px solid rgba(99, 102, 241, 0.35);
                box-shadow:
                    0 14px 36px rgba(2, 6, 23, 0.65),
                    0 0 24px rgba(56, 189, 248, 0.12);
                margin-bottom: 1.1rem;
            }

            .saas-badge {
                display: inline-block;
                padding: 0.24rem 0.72rem;
                border-radius: 999px;
                font-size: 0.76rem;
                font-weight: 700;
                letter-spacing: 0.04em;
                text-transform: uppercase;
                color: #7DD3FC;
                background: rgba(56, 189, 248, 0.12);
                border: 1px solid rgba(56, 189, 248, 0.35);
                margin-bottom: 0.55rem;
            }

            .saas-hero h1 {
                margin: 0;
                font-size: 2rem;
                font-weight: 800;
                background: linear-gradient(90deg, #F8FAFC 0%, #7DD3FC 52%, #C084FC 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
            }

            .saas-hero p {
                margin: 0.45rem 0 0 0;
                color: #CBD5E1;
                font-size: 0.98rem;
                line-height: 1.55;
            }

            .saas-section-head {
                display: flex;
                align-items: center;
                gap: 0.7rem;
                margin: 0.6rem 0 0.85rem 0;
            }

            .saas-section-head h2, .saas-section-head h3 {
                margin: 0;
                font-weight: 700;
                color: #F8FAFC;
                letter-spacing: -0.01em;
            }

            .glass-card {
                background: rgba(15, 23, 42, 0.68);
                backdrop-filter: blur(12px);
                border: 1px solid rgba(125, 211, 252, 0.20);
                border-radius: 16px;
                padding: 1.15rem 1.25rem;
                box-shadow: 0 10px 26px rgba(2, 6, 23, 0.48);
                transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
            }

            .glass-card:hover {
                border-color: rgba(168, 85, 247, 0.45);
                box-shadow: 0 12px 30px rgba(2, 6, 23, 0.6), 0 0 18px rgba(56, 189, 248, 0.14);
            }

            [data-testid="stPlotlyChart"] {
                background: rgba(15, 23, 42, 0.68);
                border: 1px solid rgba(125, 211, 252, 0.22);
                border-radius: 16px;
                padding: 0.45rem;
                box-shadow: 0 10px 26px rgba(2, 6, 23, 0.48);
            }

            .final-score-banner {
                display: flex;
                flex-wrap: wrap;
                align-items: center;
                justify-content: center;
                gap: 2.2rem;
                padding: 1.5rem 2rem;
                border-radius: 20px;
                background: linear-gradient(145deg, rgba(15, 23, 42, 0.88), rgba(30, 27, 75, 0.72));
                backdrop-filter: blur(14px);
                text-align: center;
                margin-bottom: 1rem;
            }

            .final-score-title {
                font-size: 1.65rem;
                font-weight: 800;
                letter-spacing: 0.01em;
                color: #F8FAFC;
                text-shadow: 0 0 18px rgba(125, 211, 252, 0.45);
                margin-bottom: 0.35rem;
            }

            .final-score-number {
                font-size: 2.85rem;
                font-weight: 900;
                line-height: 1.1;
                margin-bottom: 0.45rem;
            }

            .approach-card {
                background: linear-gradient(155deg, rgba(15, 23, 42, 0.84), rgba(23, 37, 84, 0.58));
                backdrop-filter: blur(12px);
                border: 1px solid rgba(56, 189, 248, 0.32);
                border-radius: 16px;
                padding: 1.25rem 1.35rem;
                box-shadow: 0 10px 24px rgba(2, 6, 23, 0.5), 0 0 16px rgba(56, 189, 248, 0.12);
                height: 100%;
            }

            .approach-title-glow {
                font-size: 1.25rem;
                font-weight: 800;
                color: #7DD3FC;
                text-shadow: 0 0 14px rgba(56, 189, 248, 0.55);
                margin-bottom: 0.35rem;
            }

            .approach-title-purple {
                font-size: 1.25rem;
                font-weight: 800;
                color: #D8B4FE;
                text-shadow: 0 0 14px rgba(192, 132, 252, 0.55);
                margin-bottom: 0.35rem;
            }

            .approach-value {
                font-size: 2.05rem;
                font-weight: 800;
                line-height: 1.15;
                color: #F8FAFC;
                margin-bottom: 0.35rem;
            }

            .metric-sub {
                font-size: 0.84rem;
                color: #CBD5E1;
                margin-bottom: 0.65rem;
            }

            .neon-bar-track {
                width: 100%;
                height: 8px;
                border-radius: 999px;
                background: rgba(15, 23, 42, 0.9);
                border: 1px solid rgba(148, 163, 184, 0.18);
                overflow: hidden;
            }

            .neon-bar-fill {
                height: 100%;
                border-radius: 999px;
                background: linear-gradient(90deg, #38BDF8, #818CF8, #C084FC);
                box-shadow: 0 0 12px rgba(56, 189, 248, 0.65);
            }

            .count-pill {
                border-radius: 14px;
                padding: 0.9rem 1.05rem;
                backdrop-filter: blur(10px);
                border: 1px solid rgba(255, 255, 255, 0.12);
                box-shadow: 0 8px 20px rgba(2, 6, 23, 0.42);
            }

            .count-strong {
                background: linear-gradient(135deg, rgba(16, 185, 129, 0.18), rgba(6, 78, 59, 0.35));
                border-color: rgba(52, 211, 153, 0.45);
            }

            .count-partial {
                background: linear-gradient(135deg, rgba(245, 158, 11, 0.18), rgba(120, 53, 15, 0.35));
                border-color: rgba(251, 191, 36, 0.45);
            }

            .count-missing {
                background: linear-gradient(135deg, rgba(244, 63, 94, 0.18), rgba(136, 19, 55, 0.35));
                border-color: rgba(251, 113, 133, 0.45);
            }

            .upload-zone-header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                margin-bottom: 0.5rem;
            }

            .format-badges span {
                display: inline-block;
                padding: 0.18rem 0.52rem;
                border-radius: 7px;
                font-size: 0.74rem;
                font-weight: 700;
                margin-left: 0.35rem;
                background: rgba(56, 189, 248, 0.14);
                color: #7DD3FC;
                border: 1px solid rgba(56, 189, 248, 0.32);
            }

            [data-testid="stFileUploader"] section {
                background: rgba(9, 15, 32, 0.75) !important;
                border: 1.5px dashed rgba(56, 189, 248, 0.45) !important;
                border-radius: 14px !important;
                transition: all 0.22s ease !important;
            }

            [data-testid="stFileUploader"] section:hover {
                border-color: #C084FC !important;
                box-shadow: 0 0 18px rgba(168, 85, 247, 0.25) !important;
                background: rgba(15, 23, 42, 0.9) !important;
            }

            .stButton > button[kind="primary"] {
                background: linear-gradient(90deg, #0284C7 0%, #6366F1 52%, #9333EA 100%) !important;
                color: #FFFFFF !important;
                font-weight: 700 !important;
                border: 1px solid rgba(192, 132, 252, 0.5) !important;
                border-radius: 12px !important;
                padding: 0.68rem 1.4rem !important;
                box-shadow: 0 8px 24px rgba(99, 102, 241, 0.35), 0 0 16px rgba(56, 189, 248, 0.25) !important;
                transition: transform 0.18s ease, box-shadow 0.18s ease !important;
            }

            .stButton > button[kind="primary"]:hover {
                transform: translateY(-1px) !important;
                box-shadow: 0 12px 28px rgba(147, 51, 234, 0.45), 0 0 22px rgba(56, 189, 248, 0.4) !important;
            }

            .tip-card {
                background: rgba(15, 23, 42, 0.72);
                backdrop-filter: blur(10px);
                border: 1px solid rgba(129, 140, 248, 0.26);
                border-radius: 15px;
                padding: 1.05rem 1.2rem;
                margin-bottom: 0.9rem;
                box-shadow: 0 8px 22px rgba(2, 6, 23, 0.42);
            }

            .tip-card h4 {
                margin: 0 0 0.55rem 0;
                color: #93C5FD;
                font-size: 1rem;
            }

            [data-testid="stDataFrame"] {
                border-radius: 14px;
                overflow: hidden;
                border: 1px solid rgba(125, 211, 252, 0.22);
            }

            [data-testid="stExpander"] {
                background: rgba(15, 23, 42, 0.62);
                border: 1px solid rgba(129, 140, 248, 0.25);
                border-radius: 14px;
            }

            .stTabs [data-baseweb="tab-list"] {
                gap: 0.45rem;
            }

            .stTabs [data-baseweb="tab"] {
                background: rgba(15, 23, 42, 0.65);
                border-radius: 10px 10px 0 0;
                border: 1px solid rgba(148, 163, 184, 0.2);
                color: #CBD5E1;
                padding: 0.55rem 1rem;
            }

            .stTabs [aria-selected="true"] {
                background: linear-gradient(135deg, rgba(56, 189, 248, 0.22), rgba(168, 85, 247, 0.22)) !important;
                color: #FFFFFF !important;
                border-color: rgba(168, 85, 247, 0.55) !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    """Render the main futuristic AI SaaS header and overview."""
    st.set_page_config(
        page_title="Multi-Domain AI CV Analyzer",
        page_icon="⚡",
        layout="wide",
    )
    inject_saas_theme()
    hero_html = (
        '<div class="saas-hero">'
        f"{_ai_header_media_html()}"
        '<div style="flex:1;">'
        '<div class="saas-badge">⚡ AI Talent &amp; Resume Intelligence Platform</div>'
        "<h1>Multi-Domain AI CV Analyzer</h1>"
        "<p>"
        "Intelligent skill extraction, lexical matching (<b>TF-IDF + Cosine Similarity</b>), "
        "contextual semantic matching (<b>Sentence Transformers + Cosine Similarity</b>), "
        "personalized CV improvement guidance, and exportable PDF reports."
        "</p>"
        "</div>"
        "</div>"
    )
    st.markdown(hero_html, unsafe_allow_html=True)


def compute_overall_match_score(
    tfidf_score: float,
    transformer_score: float,
    coverage_score: float,
) -> float:
    """
    Compute a balanced summary reference index combining:
    - 45% Skill Coverage Score
    - 35% Sentence Transformers Semantic Similarity
    - 20% TF-IDF Lexical Similarity
    """
    overall = (
        0.45 * float(coverage_score)
        + 0.35 * float(transformer_score)
        + 0.20 * float(tfidf_score)
    )
    return max(0.0, min(1.0, round(overall, 4)))


def render_core_metrics(
    tfidf_score: float,
    transformer_score: float,
    coverage_score: float,
    strong_count: int,
    partial_count: int,
    missing_count: int,
) -> None:
    """
    Render:
    - Centered final score (Skill Coverage Score) with a glowing radial progress ring
      colored dynamically (green = strong, orange = partial, red = weak).
    - Two approach cards below side-by-side: TF-IDF Similarity on the left and
      Sentence Transformers Similarity on the right, with larger glowing titles.
    - Strong / Partial / Missing skill counters.
    """
    pct_tfidf = max(0.0, min(100.0, round(tfidf_score * 100, 1)))
    pct_sem = max(0.0, min(100.0, round(transformer_score * 100, 1)))
    pct_cov = max(0.0, min(100.0, round(coverage_score * 100, 1)))

    main_color, glow_color, tier_label, tier_bg = _score_tier_palette(pct_cov)
    ring_svg = _radial_progress_svg(pct_cov)

    final_banner_html = (
        f'<div class="final-score-banner" style="border: 1.5px solid {main_color}; '
        f'box-shadow: 0 14px 34px rgba(2, 6, 23, 0.65), 0 0 26px {glow_color};">'
        "<div>"
        f'<span style="display:inline-block;padding:0.22rem 0.7rem;border-radius:999px;'
        f'font-size:0.74rem;font-weight:800;letter-spacing:0.06em;color:{main_color};'
        f'background:{tier_bg};border:1px solid {main_color};margin-bottom:0.5rem;">'
        f"FINAL RESULT • {tier_label}</span>"
        '<div class="final-score-title">Skill Coverage Score (Final Score)</div>'
        f'<div class="final-score-number" style="color:{main_color};'
        f'text-shadow:0 0 20px {glow_color};">{pct_cov:.1f}%</div>'
        '<div style="font-size:0.9rem;color:#CBD5E1;">'
        "Primary job-skill coverage score: Strong (1.0) &amp; Partial (0.5)"
        "</div>"
        "</div>"
        f"<div>{ring_svg}</div>"
        "</div>"
    )
    st.markdown(final_banner_html, unsafe_allow_html=True)

    st.markdown("<div style='height: 0.45rem;'></div>", unsafe_allow_html=True)

    left_app, right_app = st.columns(2)
    with left_app:
        tfidf_card_html = (
            '<div class="approach-card">'
            '<div class="approach-title-glow">1. TF-IDF Similarity</div>'
            '<div class="metric-sub">Lexical &amp; n-gram cosine similarity</div>'
            f'<div class="approach-value">{pct_tfidf:.1f}%</div>'
            '<div class="neon-bar-track">'
            f'<div class="neon-bar-fill" style="width: {pct_tfidf}%;"></div>'
            "</div>"
            "</div>"
        )
        st.markdown(tfidf_card_html, unsafe_allow_html=True)

    with right_app:
        sem_card_html = (
            '<div class="approach-card">'
            '<div class="approach-title-purple">2. Sentence Transformers Similarity</div>'
            '<div class="metric-sub">Semantic contextual vector similarity</div>'
            f'<div class="approach-value">{pct_sem:.1f}%</div>'
            '<div class="neon-bar-track">'
            f'<div class="neon-bar-fill" style="width: {pct_sem}%;"></div>'
            "</div>"
            "</div>"
        )
        st.markdown(sem_card_html, unsafe_allow_html=True)

    st.markdown("<div style='height: 0.85rem;'></div>", unsafe_allow_html=True)

    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown(
            f'<div class="count-pill count-strong">'
            f'<div style="font-size: 0.8rem; color: #A7F3D0; font-weight: 700;">✅ STRONG SKILLS</div>'
            f'<div style="font-size: 1.55rem; font-weight: 800; color: #ECFDF5;">{strong_count}</div>'
            f"</div>",
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            f'<div class="count-pill count-partial">'
            f'<div style="font-size: 0.8rem; color: #FDE68A; font-weight: 700;">⚡ PARTIAL SKILLS</div>'
            f'<div style="font-size: 1.55rem; font-weight: 800; color: #FFFBEB;">{partial_count}</div>'
            f"</div>",
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            f'<div class="count-pill count-missing">'
            f'<div style="font-size: 0.8rem; color: #FECDD3; font-weight: 700;">⛔ MISSING SKILLS</div>'
            f'<div style="font-size: 1.55rem; font-weight: 800; color: #FFF1F2;">{missing_count}</div>'
            f"</div>",
            unsafe_allow_html=True,
        )

    st.caption(
        "⚠️ **Important Interpretation Note:** Textual similarity and skill coverage reflect alignment "
        "between the CV text and job description—they do not by themselves guarantee real-world "
        "professional competence or depth of experience."
    )


def render_academic_comparison_and_charts(
    tfidf_score: float,
    transformer_score: float,
    coverage_score: float,
    strong_count: int,
    partial_count: int,
    missing_count: int,
    shared_terms: Optional[List[str]] = None,
) -> None:
    """Render glowing Plotly curves & bars with real analysis metrics, plus academic comparison."""
    section_head_html = (
        '<div class="saas-section-head">'
        f"{_analytics_mini_svg()}"
        "<div>"
        '<h2 style="font-size: 1.35rem;">Visual Analytics &amp; Academic Comparison</h2>'
        "</div>"
        "</div>"
    )
    st.markdown(section_head_html, unsafe_allow_html=True)

    pct_tfidf = round(tfidf_score * 100, 1)
    pct_sem = round(transformer_score * 100, 1)
    pct_cov = round(coverage_score * 100, 1)

    ch_left, ch_right = st.columns(2)

    with ch_left:
        st.markdown(
            '<div class="glass-card" style="padding:0.85rem 1.1rem;margin-bottom:0.5rem;">'
            '<div style="font-weight:700;font-size:1rem;color:#F8FAFC;">'
            "📈 Similarity &amp; Skill Coverage Curve (%)"
            "</div>"
            "</div>",
            unsafe_allow_html=True,
        )
        if PLOTLY_AVAILABLE and go is not None:
            labels_m = [
                "1. TF-IDF\n(Lexical)",
                "2. Sentence\nTransformers",
                "3. Skill Coverage\n(Final)",
            ]
            vals_m = [pct_tfidf, pct_sem, pct_cov]

            fig_curve = go.Figure()
            fig_curve.add_trace(
                go.Scatter(
                    x=labels_m,
                    y=vals_m,
                    mode="lines+markers+text",
                    name="Score (%)",
                    text=[f"{v:.1f}%" for v in vals_m],
                    textposition="top center",
                    textfont=dict(color="#E0F2FE", size=12),
                    line=dict(color="#38BDF8", width=3.5, shape="spline", smoothing=0.65),
                    marker=dict(
                        size=11,
                        color=["#38BDF8", "#818CF8", "#C084FC"],
                        line=dict(color="#F8FAFC", width=2),
                    ),
                    fill="tozeroy",
                    fillcolor="rgba(56, 189, 248, 0.14)",
                )
            )
            fig_curve.update_layout(
                paper_bgcolor="rgba(15, 23, 42, 0.68)",
                plot_bgcolor="rgba(9, 15, 32, 0.55)",
                font=dict(color="#E2E8F0", size=12),
                margin=dict(l=18, r=18, t=28, b=18),
                height=290,
                showlegend=False,
                yaxis=dict(
                    range=[0, 112],
                    ticksuffix="%",
                    gridcolor="rgba(148, 163, 184, 0.14)",
                    zerolinecolor="rgba(148, 163, 184, 0.25)",
                ),
                xaxis=dict(gridcolor="rgba(148, 163, 184, 0.08)"),
            )
            st.plotly_chart(fig_curve, use_container_width=True)
        else:
            scores_df = pd.DataFrame(
                {"Score (%)": [pct_tfidf, pct_sem, pct_cov]},
                index=["TF-IDF", "Sentence Transformers", "Skill Coverage"],
            )
            st.line_chart(scores_df, height=250)

    with ch_right:
        st.markdown(
            '<div class="glass-card" style="padding:0.85rem 1.1rem;margin-bottom:0.5rem;">'
            '<div style="font-weight:700;font-size:1rem;color:#F8FAFC;">'
            "🎯 Job Skill Classification Bars"
            "</div>"
            "</div>",
            unsafe_allow_html=True,
        )
        if PLOTLY_AVAILABLE and go is not None:
            cats = ["Strong", "Partial", "Missing"]
            counts = [strong_count, partial_count, missing_count]
            bar_colors = ["#10B981", "#F59E0B", "#F43F5E"]

            fig_bars = go.Figure()
            fig_bars.add_trace(
                go.Bar(
                    x=cats,
                    y=counts,
                    text=[str(c) for c in counts],
                    textposition="outside",
                    textfont=dict(color="#F8FAFC", size=13),
                    marker=dict(
                        color=bar_colors,
                        line=dict(color="rgba(255,255,255,0.28)", width=1.2),
                        cornerradius=8,
                    ),
                )
            )
            max_y = max(counts + [1])
            fig_bars.update_layout(
                paper_bgcolor="rgba(15, 23, 42, 0.68)",
                plot_bgcolor="rgba(9, 15, 32, 0.55)",
                font=dict(color="#E2E8F0", size=12),
                margin=dict(l=18, r=18, t=28, b=18),
                height=290,
                showlegend=False,
                yaxis=dict(
                    range=[0, max_y * 1.22],
                    dtick=max(1, int(max_y // 4)) if max_y >= 4 else 1,
                    gridcolor="rgba(148, 163, 184, 0.14)",
                    zerolinecolor="rgba(148, 163, 184, 0.25)",
                ),
                xaxis=dict(gridcolor="rgba(148, 163, 184, 0.08)"),
            )
            st.plotly_chart(fig_bars, use_container_width=True)
        else:
            counts_df = pd.DataFrame(
                {"Skill Count": [strong_count, partial_count, missing_count]},
                index=["Strong", "Partial", "Missing"],
            )
            st.bar_chart(counts_df, height=250)

        total_sk = max(1, strong_count + partial_count + missing_count)
        st.caption(
            f"Evaluated {strong_count + partial_count + missing_count} job skills: "
            f"Strong {strong_count / total_sk * 100:.1f}% • "
            f"Partial {partial_count / total_sk * 100:.1f}% • "
            f"Missing {missing_count / total_sk * 100:.1f}%"
        )

    st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)

    with st.expander(
        "🎓 Academic Comparison: Approach A (TF-IDF) vs. Approach B (Sentence Transformers)",
        expanded=True,
    ):
        a_col, b_col = st.columns(2)
        with a_col:
            st.markdown("#### Approach A: TF-IDF + Cosine Similarity")
            st.markdown(
                "- **How it works:** Converts texts into weighted term/bigram vectors based on term frequency "
                "and inverse document frequency, then computes cosine angle similarity.\n"
                "- **Strengths:** Fast, transparent, and strong at exact keyword/terminology overlap.\n"
                "- **Limitations:** Misses synonyms, paraphrases, and conceptual equivalents written differently."
            )
        with b_col:
            st.markdown("#### Approach B: Sentence Transformers + Cosine Similarity")
            st.markdown(
                "- **How it works:** Encodes phrases/texts into dense semantic embeddings locally and measures "
                "meaning similarity in vector space.\n"
                "- **Strengths:** Captures semantic equivalence and related domain concepts across wording styles.\n"
                "- **Limitations:** High semantic proximity does not always equal exact or verified tool mastery."
            )

        if shared_terms:
            st.markdown(f"**Top Shared Lexical Terms (TF-IDF):** `{'`, `'.join(shared_terms)}`")


def render_extracted_skills_and_context(
    skills_data: Dict[str, object],
) -> None:
    """Render extracted job/CV skills, domain detection, and profile metadata."""
    st.subheader("🔎 Extracted Skills & Profile Context")

    job_skills: List[str] = skills_data.get("job_skills", [])  # type: ignore[assignment]
    cv_skills: List[str] = skills_data.get("cv_skills", [])  # type: ignore[assignment]
    job_domain: str = str(skills_data.get("job_domain", "General / Multi-Domain"))
    cv_domain: str = str(skills_data.get("cv_domain", "General / Multi-Domain"))
    job_dyn: List[str] = skills_data.get("job_dynamic_skills", [])  # type: ignore[assignment]
    cv_dyn: List[str] = skills_data.get("cv_dynamic_skills", [])  # type: ignore[assignment]

    m1, m2 = st.columns(2)
    m1.caption(f"**Detected Job Domain:** `{job_domain}` | **Dynamic Terms:** {len(job_dyn)}")
    m2.caption(f"**Detected CV Domain:** `{cv_domain}` | **Dynamic Terms:** {len(cv_dyn)}")

    def _build_skill_card(
        heading: str,
        skills: List[str],
        empty_msg: str,
        accent_border: str,
        accent_bg: str,
        accent_text: str,
    ) -> str:
        safe_heading = re.sub(r"[<>]", "", str(heading))
        if skills:
            chips = "".join(
                f'<span style="display:inline-block;margin:0.2rem;padding:0.3rem 0.65rem;'
                f'border-radius:999px;font-size:0.81rem;font-weight:600;line-height:1.3;'
                f'color:{accent_text};background:{accent_bg};border:1px solid {accent_border};">'
                f"{re.sub(r'[<>]', '', str(sk))}</span>"
                for sk in skills
            )
            body_html = (
                '<div style="display:flex;flex-wrap:wrap;gap:0.12rem;margin-top:0.5rem;">'
                f"{chips}</div>"
            )
        else:
            safe_empty = re.sub(r"[<>]", "", str(empty_msg))
            body_html = (
                '<div style="margin-top:0.5rem;color:#94A3B8;font-size:0.88rem;">'
                f"{safe_empty}</div>"
            )

        return (
            '<div class="glass-card" style="width:100%;box-sizing:border-box;">'
            f'<div style="font-weight:700;font-size:0.98rem;color:#F8FAFC;margin:0;padding:0;">{safe_heading}</div>'
            f"{body_html}"
            "</div>"
        )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            _build_skill_card(
                heading=f"Job Description Skills ({len(job_skills)}):",
                skills=job_skills,
                empty_msg="No explicit skills were extracted from the job description.",
                accent_border="rgba(56, 189, 248, 0.38)",
                accent_bg="rgba(56, 189, 248, 0.12)",
                accent_text="#BAE6FD",
            ),
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            _build_skill_card(
                heading=f"CV Skills ({len(cv_skills)}):",
                skills=cv_skills,
                empty_msg="No explicit skills were extracted from the CV.",
                accent_border="rgba(192, 132, 252, 0.40)",
                accent_bg="rgba(168, 85, 247, 0.14)",
                accent_text="#E9D5FF",
            ),
            unsafe_allow_html=True,
        )

    cv_sections: Dict[str, List[str]] = skills_data.get("cv_sections", {})  # type: ignore[assignment]
    exp_list = cv_sections.get("experience", [])
    edu_list = cv_sections.get("education", [])
    cert_list = cv_sections.get("certifications", [])

    if exp_list or edu_list or cert_list:
        with st.expander("📌 Detected Experience, Education & Certifications in CV"):
            if exp_list:
                st.markdown("**Experience Mentions:** " + " • ".join(exp_list))
            if edu_list:
                st.markdown("**Education / Qualifications:** " + " • ".join(edu_list))
            if cert_list:
                st.markdown("**Certifications:** " + " • ".join(cert_list))


def render_classification_results(classification: Dict[str, object]) -> None:
    """Render Strong, Partial, and Missing skills with reasoning and detailed matching table."""
    st.subheader("🏷️ Job Skill Classification (Strong / Partial / Missing)")

    strong: List[str] = classification.get("strong", [])  # type: ignore[assignment]
    partial: List[str] = classification.get("partial", [])  # type: ignore[assignment]
    missing: List[str] = classification.get("missing", [])  # type: ignore[assignment]
    details: List[Dict[str, object]] = classification.get("details", [])  # type: ignore[assignment]

    col_s, col_p, col_m = st.columns(3)

    with col_s:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown(f"#### ✅ Strong ({len(strong)})")
        if strong:
            for item in strong:
                st.markdown(f"- {item}")
        else:
            st.caption("No strong skill matches identified.")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_p:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown(f"#### ⚡ Partial ({len(partial)})")
        if partial:
            for item in partial:
                st.markdown(f"- {item}")
        else:
            st.caption("No partial skill matches identified.")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_m:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown(f"#### ⛔ Missing ({len(missing)})")
        if missing:
            for item in missing:
                st.markdown(f"- {item}")
        else:
            st.caption("No missing skills identified.")
        st.markdown("</div>", unsafe_allow_html=True)

    if details:
        st.markdown("#### 📋 Detailed Skill Matching & Classification Reasoning")
        df = pd.DataFrame(details)
        rename_map = {
            "job_skill": "Job Skill",
            "priority": "Priority",
            "category": "Category",
            "match_type": "Match Type",
            "matched_cv_skill": "Best CV Match",
            "semantic_score": "Score",
            "reason": "Classification Reason",
        }
        existing_cols = [c for c in rename_map if c in df.columns]
        df = df[existing_cols].rename(columns=rename_map)
        st.dataframe(df, use_container_width=True, hide_index=True)


def build_improvement_tips(
    classification: Dict[str, object],
    skills_data: Dict[str, object],
    tfidf_score: float,
    transformer_score: float,
) -> Dict[str, List[str]]:
    """
    Generate personalized, grounded CV improvement tips without inventing any
    skills, experiences, or certifications for the candidate.
    """
    strong: List[str] = classification.get("strong", [])  # type: ignore[assignment]
    partial: List[str] = classification.get("partial", [])  # type: ignore[assignment]
    missing: List[str] = classification.get("missing", [])  # type: ignore[assignment]
    details: List[Dict[str, object]] = classification.get("details", [])  # type: ignore[assignment]
    job_domain: str = str(skills_data.get("job_domain", "General / Multi-Domain"))

    missing_tips: List[str] = []
    if missing:
        for skill in missing[:6]:
            missing_tips.append(
                f"**{skill}:** Listed in the job description without clear evidence in your CV. "
                f"If you plan to target roles requiring {skill}, build hands-on practice or coursework "
                f"in {skill} and document genuine work or academic tasks once completed."
            )
        if len(missing) > 6:
            missing_tips.append(
                f"Additional {len(missing) - 6} unmatched job skills were identified; prioritize those "
                f"marked as Required before optional items."
            )
    else:
        missing_tips.append(
            "All extracted job description skills have at least partial or strong coverage in your CV."
        )

    partial_tips: List[str] = []
    if partial:
        partial_lookup = {
            str(d.get("job_skill")): d for d in details if d.get("category") == "Partial"
        }
        for skill in partial[:5]:
            info = partial_lookup.get(skill, {})
            best_cv = info.get("matched_cv_skill", "related skills")
            partial_tips.append(
                f"**{skill}:** Currently aligned partially with '{best_cv}'. If you have real experience "
                f"directly involving {skill}, state the exact tool/method and context clearly rather than "
                f"relying only on broader terms."
            )
    else:
        partial_tips.append(
            "No partial-only skills require clarification; review your Strong skills to ensure measurable impact."
        )

    content_tips: List[str] = [
        "Use concrete action verbs (e.g., designed, implemented, analyzed, coordinated, improved) "
        "paired with clear scope and measurable outcomes where genuinely achieved.",
        "Align key terminology in your experience and project bullets with accurate domain phrasing "
        "when it truthfully reflects the work you performed.",
    ]
    if tfidf_score < 0.25 and transformer_score >= 0.45:
        content_tips.append(
            "Your semantic alignment is noticeably higher than your lexical (TF-IDF) score—ensure "
            "key domain nouns and tools you genuinely used are explicitly named in your bullets."
        )

    domain_guidance: Dict[str, str] = {
        "IT & Software Engineering": "Consider relevant technical documentation, code repositories, testing practices, or cloud/deployment fundamentals aligned with your actual experience.",
        "Accounting & Finance": "Highlight exact accounting standards, reporting cycles, reconciliation workflows, or ERP/spreadsheet tools you have genuinely used.",
        "Oil & Gas Engineering": "Emphasize safety/HSE awareness, technical standards, field/simulation tools, and operational workflows relevant to your background.",
        "Healthcare & Medicine": "Focus on clinical/care protocols, documentation accuracy, regulatory/safety standards, and verified credentials.",
        "Marketing": "Highlight campaign objectives, channel mix, analytics/reporting methods, and audience/content outcomes you actually delivered.",
        "Human Resources": "Clarify recruitment stages, HRIS/reporting workflows, policy adherence, and employee lifecycle support experience.",
    }
    prof_tips: List[str] = [
        domain_guidance.get(
            job_domain,
            f"Review industry-standard tools, workflows, and recognized certifications in {job_domain} "
            f"that match your background and career goals.",
        ),
        "Never add skills, tools, projects, or certifications to your CV that you have not genuinely practiced or earned.",
    ]

    writing_tips: List[str] = [
        "Keep section headings clean and standard (Summary, Experience, Education, Skills, Certifications) "
        "so both human recruiters and automated parsers read your CV reliably.",
        "Group skills logically (e.g., by domain, tools, or competencies) and keep bullet points concise and scannable.",
    ]

    action_plan: List[str] = []
    step = 1
    if missing:
        action_plan.append(
            f"**Step {step} (High Priority):** Address top missing job skills ({', '.join(missing[:3])}) "
            f"through genuine study/practice or clarify if any are already part of your background."
        )
        step += 1
    if partial:
        action_plan.append(
            f"**Step {step} (Medium Priority):** Strengthen evidence and specificity for partial skills "
            f"({', '.join(partial[:3])}) with accurate project or role context."
        )
        step += 1
    if strong:
        action_plan.append(
            f"**Step {step} (Refinement):** Showcase your strongest verified matches ({', '.join(strong[:3])}) "
            f"prominently with clear, honest impact statements."
        )
        step += 1
    action_plan.append(
        f"**Step {step} (Final Polish):** Proofread formatting, consistency, and accuracy before submitting."
    )

    return {
        "A. Missing Skills Recommendations": missing_tips,
        "B. Partial Skills Improvement": partial_tips,
        "C. CV Content Improvement": content_tips,
        "D. Professional Recommendations": prof_tips,
        "E. CV Writing Tips": writing_tips,
        "F. Action Plan": action_plan,
    }


def render_improvement_tips(tips_sections: Dict[str, List[str]]) -> None:
    """Render the personalized 'How to Improve Your CV' section in styled SaaS cards."""
    st.subheader("💡 How to Improve Your CV")
    st.caption(
        "Personalized recommendations grounded in your actual analysis results—without fabricating "
        "skills, experience, or credentials."
    )

    keys = list(tips_sections.keys())
    for idx in range(0, len(keys), 2):
        cols = st.columns(2)
        for col_idx in range(2):
            if idx + col_idx >= len(keys):
                continue
            section_title = keys[idx + col_idx]
            items = tips_sections[section_title]
            with cols[col_idx]:
                bullets_html = "".join(f"<li>{b}</li>" for b in items)
                tip_card_html = (
                    '<div class="tip-card">'
                    f"<h4>{section_title}</h4>"
                    '<ul style="margin: 0; padding-left: 1.15rem; color: #E2E8F0; line-height: 1.55;">'
                    f"{bullets_html}"
                    "</ul>"
                    "</div>"
                )
                st.markdown(tip_card_html, unsafe_allow_html=True)


def generate_pdf_report(
    cv_name: str,
    job_domain: str,
    cv_domain: str,
    overall_score: float,
    tfidf_score: float,
    transformer_score: float,
    coverage_score: float,
    classification: Dict[str, object],
    tips_sections: Dict[str, List[str]],
) -> Optional[bytes]:
    """Generate a clean, downloadable English PDF report using fpdf2 safely."""
    if not FPDF_AVAILABLE or FPDF is None:
        return None

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.set_left_margin(14)
    pdf.set_right_margin(14)
    pdf.add_page()

    usable_w = max(40.0, float(pdf.epw))

    def add_heading(title: str) -> None:
        pdf.ln(3)
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_text_color(25, 55, 109)
        pdf.cell(usable_w, 7, _latin_safe(title), new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(200, 210, 225)
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.l_margin + usable_w, pdf.get_y())
        pdf.ln(2)
        pdf.set_text_color(30, 30, 30)

    def add_body_line(text: str, bold: bool = False) -> None:
        pdf.set_x(pdf.l_margin)
        pdf.set_font("Helvetica", "B" if bold else "", 10)
        safe = _latin_safe(re.sub(r"\*\*", "", text))
        if not safe.strip():
            return
        try:
            pdf.multi_cell(usable_w, 5.4, safe, new_x="LMARGIN", new_y="NEXT")
        except Exception:
            for sub in safe.splitlines():
                if sub.strip():
                    pdf.set_x(pdf.l_margin)
                    pdf.cell(usable_w, 5.4, sub[:90], new_x="LMARGIN", new_y="NEXT")

    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(15, 45, 95)
    pdf.cell(usable_w, 9, "AI CV / Resume Analysis Report", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(90, 90, 90)
    add_body_line(f"Candidate CV: {cv_name}")
    add_body_line(f"Detected Domains: Job ({job_domain}) | CV ({cv_domain})")

    add_heading("1. Similarity & Skill Coverage Scores")
    add_body_line(f"1. TF-IDF Similarity: {tfidf_score * 100:.1f}%")
    add_body_line(f"2. Sentence Transformers Similarity: {transformer_score * 100:.1f}%")
    add_body_line(f"3. Skill Coverage Score (Main Score): {coverage_score * 100:.1f}%", bold=True)
    add_body_line(f"Weighted Reference Index: {overall_score * 100:.1f}%")

    strong: List[str] = classification.get("strong", [])  # type: ignore[assignment]
    partial: List[str] = classification.get("partial", [])  # type: ignore[assignment]
    missing: List[str] = classification.get("missing", [])  # type: ignore[assignment]

    add_heading("2. Skill Classification Summary")
    add_body_line(f"Strong ({len(strong)}): " + (", ".join(strong) if strong else "None"))
    add_body_line(f"Partial ({len(partial)}): " + (", ".join(partial) if partial else "None"))
    add_body_line(f"Missing ({len(missing)}): " + (", ".join(missing) if missing else "None"))

    add_heading("3. How to Improve Your CV")
    for sec_name, bullets in tips_sections.items():
        add_body_line(sec_name, bold=True)
        for b in bullets[:3]:
            add_body_line(f"  - {b}")

    output = pdf.output(dest="S")
    if isinstance(output, (bytes, bytearray)):
        return bytes(output)
    return str(output).encode("latin-1", errors="replace")


def render_pdf_download_button(
    cv_name: str,
    skills_data: Dict[str, object],
    overall_score: float,
    tfidf_score: float,
    transformer_score: float,
    coverage_score: float,
    classification: Dict[str, object],
    tips_sections: Dict[str, List[str]],
    key_suffix: str = "single",
) -> None:
    """Render a button/download trigger for the PDF analysis report."""
    st.subheader("📥 Export PDF Report")
    pdf_bytes = generate_pdf_report(
        cv_name=cv_name,
        job_domain=str(skills_data.get("job_domain", "General / Multi-Domain")),
        cv_domain=str(skills_data.get("cv_domain", "General / Multi-Domain")),
        overall_score=overall_score,
        tfidf_score=tfidf_score,
        transformer_score=transformer_score,
        coverage_score=coverage_score,
        classification=classification,
        tips_sections=tips_sections,
    )
    if pdf_bytes:
        safe_filename = re.sub(r"[^A-Za-z0-9_\-]", "_", cv_name.rsplit(".", 1)[0]) + "_CV_Report.pdf"
        st.download_button(
            label=f"⬇️ Download PDF Report ({safe_filename})",
            data=pdf_bytes,
            file_name=safe_filename,
            mime="application/pdf",
            key=f"pdf_dl_{key_suffix}",
        )
    else:
        st.info(
            "PDF export requires `fpdf2` in your virtual environment. Install it with: `pip install fpdf2`"
        )