# app.py
# AI Resume Analyzer & ATS Checker — Main Streamlit Application
# Run with: streamlit run app.py

import streamlit as st
import pandas as pd
import time
import io
import os
import sys

# Add project root to path so modules can be imported cleanly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ─── Import modules ─────────────────────────────────────────────────────────
from modules.pdf_reader import extract_text_from_pdf, extract_contact_info, detect_sections
from modules.preprocess import preprocess_text, get_word_frequency
from modules.skill_extractor import load_skills_db, extract_skills, get_missing_skills, get_matched_skills, calculate_skill_match_score
from modules.ats_calculator import check_education_presence, check_experience_presence, check_projects_presence, calculate_keyword_density, calculate_ats_score, get_ats_rating
from modules.matcher import compute_similarity, get_common_keywords, get_unique_job_keywords
from modules.recommendations import generate_recommendations, generate_resume_summary
from modules.visualization import create_ats_gauge, create_skill_match_donut, create_skills_bar_chart, create_keyword_frequency_chart, create_score_breakdown_radar

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────
def load_css():
    """Inject comprehensive custom CSS for the dark dashboard UI."""
    st.markdown("""
    <style>
    /* ── Google Fonts ── */
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    /* ── Base Reset ── */
    html, body, [class*="css"] {
        font-family: 'Space Grotesk', sans-serif;
    }
    
    /* ── App Background ── */
    .stApp {
        background: #080B14;
        color: #E0E0E0;
    }
    
    /* ── Hide Streamlit branding ── */
    #MainMenu, footer, header { visibility: hidden; }
    .stDeployButton { display: none; }

    /* ── Sidebar styling ── */
    [data-testid="stSidebar"] {
        background: #0D1117 !important;
        border-right: 1px solid rgba(108,99,255,0.2);
    }
    [data-testid="stSidebar"] .stMarkdown p {
        color: #aaa;
        font-size: 0.85rem;
    }

    /* ── Hero Section ── */
    .hero-container {
        background: linear-gradient(135deg, #0F0C29, #302B63, #24243E);
        border-radius: 20px;
        padding: 60px 40px;
        text-align: center;
        margin-bottom: 30px;
        position: relative;
        overflow: hidden;
        border: 1px solid rgba(108,99,255,0.3);
    }
    .hero-container::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(ellipse at center, rgba(108,99,255,0.15) 0%, transparent 70%);
        animation: pulse 4s ease-in-out infinite;
    }
    @keyframes pulse {
        0%, 100% { opacity: 0.5; transform: scale(1); }
        50% { opacity: 1; transform: scale(1.05); }
    }
    .hero-badge {
        display: inline-block;
        background: rgba(108,99,255,0.2);
        border: 1px solid rgba(108,99,255,0.5);
        color: #a78bfa;
        padding: 6px 18px;
        border-radius: 50px;
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 20px;
    }
    .hero-title {
        font-size: clamp(2rem, 5vw, 3.5rem);
        font-weight: 700;
        background: linear-gradient(135deg, #fff 0%, #a78bfa 50%, #4CC9F0 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        line-height: 1.2;
        margin-bottom: 16px;
    }
    .hero-subtitle {
        color: #9CA3AF;
        font-size: 1.1rem;
        font-weight: 400;
        max-width: 600px;
        margin: 0 auto 30px;
        line-height: 1.6;
    }

    /* ── Feature Cards ── */
    .feature-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 16px;
        margin: 24px 0;
    }
    .feature-card {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(108,99,255,0.2);
        border-radius: 14px;
        padding: 24px 20px;
        text-align: left;
        transition: all 0.3s ease;
        backdrop-filter: blur(10px);
    }
    .feature-card:hover {
        border-color: rgba(108,99,255,0.6);
        background: rgba(108,99,255,0.08);
        transform: translateY(-3px);
    }
    .feature-icon {
        font-size: 1.8rem;
        margin-bottom: 10px;
        display: block;
    }
    .feature-title {
        font-size: 0.95rem;
        font-weight: 600;
        color: #e0e0e0;
        margin-bottom: 6px;
    }
    .feature-desc {
        font-size: 0.8rem;
        color: #6B7280;
        line-height: 1.5;
    }

    /* ── Section Headers ── */
    .section-header {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 20px;
        padding-bottom: 12px;
        border-bottom: 1px solid rgba(255,255,255,0.06);
    }
    .section-header h2 {
        font-size: 1.3rem;
        font-weight: 600;
        color: #e0e0e0;
        margin: 0;
    }
    .section-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #6C63FF;
    }

    /* ── Upload Zone ── */
    [data-testid="stFileUploader"] {
        background: rgba(108,99,255,0.05) !important;
        border: 2px dashed rgba(108,99,255,0.35) !important;
        border-radius: 14px !important;
        transition: all 0.3s ease;
    }
    [data-testid="stFileUploader"]:hover {
        border-color: rgba(108,99,255,0.7) !important;
        background: rgba(108,99,255,0.1) !important;
    }
    [data-testid="stFileUploader"] label {
        color: #9CA3AF !important;
    }

    /* ── Textarea ── */
    .stTextArea textarea {
        background: rgba(255,255,255,0.03) !important;
        border: 1px solid rgba(108,99,255,0.25) !important;
        border-radius: 12px !important;
        color: #e0e0e0 !important;
        font-family: 'Space Grotesk', sans-serif !important;
        font-size: 0.9rem !important;
        transition: border-color 0.3s ease;
    }
    .stTextArea textarea:focus {
        border-color: rgba(108,99,255,0.7) !important;
        box-shadow: 0 0 0 3px rgba(108,99,255,0.1) !important;
    }

    /* ── Buttons ── */
    .stButton > button {
        background: linear-gradient(135deg, #6C63FF, #4CC9F0) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-family: 'Space Grotesk', sans-serif !important;
        letter-spacing: 0.5px !important;
        transition: all 0.3s ease !important;
        padding: 0.6rem 1.5rem !important;
    }
    .stButton > button:hover {
        opacity: 0.9 !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 20px rgba(108,99,255,0.35) !important;
    }

    /* ── Metric Cards ── */
    .metric-card {
        background: linear-gradient(135deg, rgba(108,99,255,0.12), rgba(76,201,240,0.06));
        border: 1px solid rgba(108,99,255,0.25);
        border-radius: 16px;
        padding: 24px 20px;
        text-align: center;
        position: relative;
        overflow: hidden;
    }
    .metric-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, #6C63FF, #4CC9F0);
    }
    .metric-value {
        font-size: 2.4rem;
        font-weight: 700;
        background: linear-gradient(135deg, #a78bfa, #4CC9F0);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        line-height: 1;
        margin-bottom: 6px;
    }
    .metric-label {
        font-size: 0.78rem;
        color: #6B7280;
        font-weight: 500;
        letter-spacing: 1px;
        text-transform: uppercase;
    }

    /* ── Info Panel (contact/sections) ── */
    .info-panel {
        background: rgba(255,255,255,0.02);
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 16px;
    }
    .info-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 8px 0;
        border-bottom: 1px solid rgba(255,255,255,0.04);
    }
    .info-row:last-child { border-bottom: none; }
    .info-label {
        font-size: 0.8rem;
        color: #6B7280;
        font-weight: 500;
    }
    .info-value {
        font-size: 0.85rem;
        color: #e0e0e0;
        font-weight: 500;
        max-width: 200px;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    /* ── Skill Tags ── */
    .skill-tags {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin: 12px 0;
    }
    .skill-tag {
        padding: 5px 12px;
        border-radius: 50px;
        font-size: 0.78rem;
        font-weight: 500;
        letter-spacing: 0.3px;
    }
    .skill-tag-found {
        background: rgba(0,200,150,0.15);
        border: 1px solid rgba(0,200,150,0.4);
        color: #00C896;
    }
    .skill-tag-missing {
        background: rgba(255,107,107,0.12);
        border: 1px solid rgba(255,107,107,0.3);
        color: #FF6B6B;
    }
    .skill-tag-neutral {
        background: rgba(108,99,255,0.15);
        border: 1px solid rgba(108,99,255,0.3);
        color: #a78bfa;
    }

    /* ── Recommendation Cards ── */
    .rec-card {
        background: rgba(255,255,255,0.02);
        border-left: 4px solid;
        border-radius: 0 12px 12px 0;
        padding: 16px 20px;
        margin-bottom: 12px;
        transition: transform 0.2s ease;
    }
    .rec-card:hover { transform: translateX(4px); }
    .rec-card-critical { border-left-color: #FF6B6B; }
    .rec-card-high { border-left-color: #FFB700; }
    .rec-card-medium { border-left-color: #4CC9F0; }
    .rec-card-low { border-left-color: #00C896; }
    .rec-title {
        font-size: 0.9rem;
        font-weight: 600;
        color: #e0e0e0;
        margin-bottom: 6px;
    }
    .rec-desc {
        font-size: 0.82rem;
        color: #9CA3AF;
        line-height: 1.6;
    }
    .rec-badge {
        display: inline-block;
        font-size: 0.68rem;
        font-weight: 600;
        padding: 2px 10px;
        border-radius: 50px;
        margin-bottom: 8px;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }
    .badge-critical { background: rgba(255,107,107,0.2); color: #FF6B6B; }
    .badge-high { background: rgba(255,183,0,0.2); color: #FFB700; }
    .badge-medium { background: rgba(76,201,240,0.2); color: #4CC9F0; }
    .badge-low { background: rgba(0,200,150,0.2); color: #00C896; }

    /* ── Summary Card ── */
    .summary-card {
        background: linear-gradient(135deg, rgba(108,99,255,0.1), rgba(76,201,240,0.05));
        border: 1px solid rgba(108,99,255,0.25);
        border-radius: 16px;
        padding: 28px 24px;
        position: relative;
        overflow: hidden;
    }
    .summary-card::after {
        content: '"';
        position: absolute;
        top: -10px;
        right: 20px;
        font-size: 8rem;
        color: rgba(108,99,255,0.1);
        font-family: Georgia, serif;
        line-height: 1;
    }
    .summary-text {
        font-size: 1rem;
        color: #d0d0d0;
        line-height: 1.8;
        font-style: italic;
    }

    /* ── Section Check Badges ── */
    .section-check {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 8px 0;
        font-size: 0.85rem;
        border-bottom: 1px solid rgba(255,255,255,0.04);
    }
    .check-icon-yes { color: #00C896; font-size: 1rem; }
    .check-icon-no { color: #FF6B6B; font-size: 1rem; }
    .check-label { color: #ccc; }

    /* ── Progress Bar ── */
    .custom-progress {
        background: rgba(255,255,255,0.06);
        border-radius: 50px;
        height: 8px;
        margin: 6px 0 16px;
        overflow: hidden;
    }
    .custom-progress-fill {
        height: 100%;
        border-radius: 50px;
        background: linear-gradient(90deg, #6C63FF, #4CC9F0);
        transition: width 1s ease;
    }

    /* ── Tab styling ── */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(255,255,255,0.02);
        border-radius: 12px;
        gap: 4px;
        padding: 4px;
        border: 1px solid rgba(255,255,255,0.06);
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: #9CA3AF;
        border-radius: 10px;
        font-weight: 500;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 0.9rem;
        padding: 8px 18px;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(108,99,255,0.25) !important;
        color: #a78bfa !important;
    }

    /* ── Divider ── */
    hr { border-color: rgba(255,255,255,0.06) !important; }

    /* ── Spinner ── */
    .stSpinner > div { border-top-color: #6C63FF !important; }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #080B14; }
    ::-webkit-scrollbar-thumb { background: rgba(108,99,255,0.4); border-radius: 3px; }

    /* ── ATS Score Banner ── */
    .ats-banner {
        border-radius: 16px;
        padding: 28px;
        text-align: center;
        margin-bottom: 8px;
        border: 1px solid rgba(108,99,255,0.3);
    }
    .ats-score-num {
        font-size: 4rem;
        font-weight: 700;
        line-height: 1;
    }
    .ats-score-label {
        font-size: 0.85rem;
        color: #9CA3AF;
        margin-top: 4px;
    }
    </style>
    """, unsafe_allow_html=True)


# ─── Helper HTML Renderers ────────────────────────────────────────────────────

def render_metric_card(value, label):
    return f"""
    <div class="metric-card">
        <div class="metric-value">{value}</div>
        <div class="metric-label">{label}</div>
    </div>
    """

def render_skill_tags(skills, tag_class):
    tags = ''.join([f'<span class="skill-tag {tag_class}">{s}</span>' for s in skills])
    return f'<div class="skill-tags">{tags}</div>'

def render_rec_card(rec):
    priority_map = {
        "Critical": ("rec-card-critical", "badge-critical"),
        "High": ("rec-card-high", "badge-high"),
        "Medium": ("rec-card-medium", "badge-medium"),
        "Low": ("rec-card-low", "badge-low"),
    }
    card_class, badge_class = priority_map.get(rec["priority"], ("rec-card-low", "badge-low"))
    return f"""
    <div class="rec-card {card_class}">
        <span class="rec-badge {badge_class}">{rec['icon']} {rec['priority']}</span>
        <div class="rec-title">{rec['title']}</div>
        <div class="rec-desc">{rec['description']}</div>
    </div>
    """

def render_section_check(label, detected):
    icon_class = "check-icon-yes" if detected else "check-icon-no"
    icon = "✓" if detected else "✗"
    return f"""
    <div class="section-check">
        <span class="{icon_class}">{icon}</span>
        <span class="check-label">{label}</span>
    </div>
    """

def render_progress_bar(pct, color=None):
    gradient = f"background: linear-gradient(90deg, #6C63FF, #4CC9F0);" if not color else f"background: {color};"
    return f"""
    <div class="custom-progress">
        <div class="custom-progress-fill" style="width:{min(pct,100)}%; {gradient}"></div>
    </div>
    """


# ─── Sidebar ─────────────────────────────────────────────────────────────────

def render_sidebar():
    """Render the navigation sidebar."""
    with st.sidebar:
        # Logo & Brand
        st.markdown("""
        <div style="text-align:center; padding: 20px 0 30px;">
            <div style="font-size:2.5rem; margin-bottom:8px;">⚡</div>
            <div style="font-size:1.1rem; font-weight:700; color:#e0e0e0;">ResumeAI</div>
            <div style="font-size:0.75rem; color:#6B7280; letter-spacing:1.5px; text-transform:uppercase;">ATS Analyzer</div>
        </div>
        <hr style="margin-bottom:20px;">
        """, unsafe_allow_html=True)
        
        # Navigation
        page = st.radio(
            "Navigation",
            ["🏠 Home", "📄 Resume Analysis", "📊 Analytics", "ℹ️ About"],
            label_visibility="collapsed"
        )
        
        st.markdown("<hr>", unsafe_allow_html=True)
        
        # Quick Tips
        st.markdown("""
        <div style="background:rgba(108,99,255,0.08); border:1px solid rgba(108,99,255,0.2); border-radius:10px; padding:14px;">
            <div style="font-size:0.78rem; color:#a78bfa; font-weight:600; margin-bottom:8px; letter-spacing:1px; text-transform:uppercase;">💡 Pro Tips</div>
            <div style="font-size:0.75rem; color:#6B7280; line-height:1.7;">
            • ATS score ≥ 70 is ideal<br>
            • Mirror JD keywords naturally<br>
            • Quantify achievements<br>
            • Use standard section names
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div style="font-size:0.72rem; color:#374151; text-align:center;">
            Built with Streamlit · Powered by ML
        </div>
        """, unsafe_allow_html=True)
        
    return page


# ─── HOME PAGE ───────────────────────────────────────────────────────────────

def render_home():
    """Render the attractive landing/home page."""
    st.markdown("""
    <div class="hero-container">
        <div class="hero-badge">✦ AI-Powered · ATS Optimized</div>
        <div class="hero-title">Analyze Your Resume<br>Like an ATS System</div>
        <div class="hero-subtitle">
            Get instant insights on your resume's ATS compatibility, skill gaps, 
            and personalized recommendations to land more interviews.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Feature Cards
    st.markdown("""
    <div class="feature-grid">
        <div class="feature-card">
            <span class="feature-icon">🎯</span>
            <div class="feature-title">ATS Score</div>
            <div class="feature-desc">Weighted compatibility score across 5 key dimensions that ATS systems evaluate.</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">🔍</span>
            <div class="feature-title">Skill Gap Detection</div>
            <div class="feature-desc">Instantly identify skills in the job description missing from your resume.</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">📈</span>
            <div class="feature-title">Job Match Analysis</div>
            <div class="feature-desc">TF-IDF + Cosine Similarity engine measures how well your resume matches the JD.</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">💡</span>
            <div class="feature-title">Smart Suggestions</div>
            <div class="feature-desc">Prioritized, actionable recommendations tailored to your specific profile.</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">📊</span>
            <div class="feature-title">Visual Analytics</div>
            <div class="feature-desc">Interactive charts for skill distribution, keyword frequency, and score breakdown.</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">🤖</span>
            <div class="feature-title">Resume Summary</div>
            <div class="feature-desc">Auto-generated professional summary based on your extracted resume content.</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # CTA
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        if st.button("🚀 Start Analysis", use_container_width=True):
            st.session_state["nav_page"] = "📄 Resume Analysis"
            st.rerun()
    
    # Stats strip
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    stats = [("90+", "Skills in Database"), ("5", "ATS Dimensions"), ("TF-IDF", "Matching Engine"), ("100%", "Free to Use")]
    for col, (val, lbl) in zip([c1, c2, c3, c4], stats):
        with col:
            st.markdown(render_metric_card(val, lbl), unsafe_allow_html=True)


# ─── RESUME ANALYSIS PAGE ────────────────────────────────────────────────────

def render_analysis():
    """Main resume analysis input and results page."""
    
    st.markdown("""
    <div class="section-header">
        <div class="section-dot"></div>
        <h2>Resume Analysis</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # ── Input Section ──
    col_upload, col_jd = st.columns([1, 1], gap="large")
    
    with col_upload:
        st.markdown("**📄 Upload Your Resume**")
        uploaded_file = st.file_uploader(
            "Drop your PDF resume here",
            type=["pdf"],
            help="Only PDF format is supported. Max 10MB.",
            label_visibility="collapsed"
        )
        
        if uploaded_file:
            st.markdown(f"""
            <div style="background:rgba(0,200,150,0.1); border:1px solid rgba(0,200,150,0.3); 
                 border-radius:10px; padding:12px 16px; margin-top:10px; font-size:0.85rem; color:#00C896;">
                ✓ <strong>{uploaded_file.name}</strong> uploaded successfully
                <span style="color:#6B7280; margin-left:8px;">({round(uploaded_file.size/1024, 1)} KB)</span>
            </div>
            """, unsafe_allow_html=True)
    
    with col_jd:
        st.markdown("**💼 Job Description**")
        job_description = st.text_area(
            "Paste the job description here...",
            height=180,
            placeholder="Paste the full job description here including required skills, responsibilities, and qualifications...",
            label_visibility="collapsed"
        )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ── Analyze Button ──
    col_btn = st.columns([2, 1, 2])
    with col_btn[1]:
        analyze_btn = st.button("⚡ Analyze Resume", use_container_width=True)
    
    st.markdown("---")
    
    # ── ANALYSIS RESULTS ──
    if analyze_btn:
        if not uploaded_file:
            st.error("⚠️ Please upload a PDF resume to continue.")
            return
        if not job_description.strip():
            st.error("⚠️ Please paste a job description to analyze against.")
            return
        
        # ── Step 1: Extract text from PDF ──
        with st.spinner("📖 Extracting text from PDF..."):
            uploaded_file.seek(0)
            resume_text = extract_text_from_pdf(uploaded_file)
            time.sleep(0.3)
        
        if not resume_text.strip():
            st.error("❌ Could not extract text from the PDF. Please ensure it is a text-based (not scanned) PDF.")
            return
        
        # ── Step 2: Extract contact info & detect sections ──
        contact_info = extract_contact_info(resume_text)
        sections = detect_sections(resume_text)
        
        # ── Step 3: Extract skills ──
        with st.spinner("🔍 Extracting skills..."):
            skills_df = load_skills_db()
            resume_skills_data = extract_skills(resume_text, skills_df)
            job_skills_data = extract_skills(job_description, skills_df)
            resume_skills = resume_skills_data["found_skills"]
            job_skills = job_skills_data["found_skills"]
            matched_skills = get_matched_skills(resume_skills, job_skills)
            missing_skills = get_missing_skills(resume_skills, job_skills)
            skill_match_score = calculate_skill_match_score(resume_skills, job_skills)
            time.sleep(0.3)
        
        # ── Step 4: Compute similarity ──
        with st.spinner("🧮 Computing resume-job similarity..."):
            match_percentage = compute_similarity(resume_text, job_description)
            common_keywords = get_common_keywords(resume_text, job_description)
            missing_keywords = get_unique_job_keywords(resume_text, job_description)
            time.sleep(0.3)
        
        # ── Step 5: Calculate ATS score ──
        with st.spinner("📊 Calculating ATS score..."):
            has_education = check_education_presence(resume_text)
            has_experience = check_experience_presence(resume_text)
            has_projects = check_projects_presence(resume_text)
            keyword_density = calculate_keyword_density(resume_text, job_description)
            
            ats_result = calculate_ats_score(
                skill_match_score, keyword_density,
                has_education, has_experience, has_projects
            )
            ats_score = ats_result["ats_score"]
            ats_label, ats_color = get_ats_rating(ats_score)
            time.sleep(0.2)
        
        # ── Step 6: Generate recommendations ──
        recommendations = generate_recommendations(
            ats_score, skill_match_score, match_percentage,
            missing_skills, has_education, has_experience, has_projects,
            sections.get("summary", False), missing_keywords, resume_text
        )
        
        # ── Step 7: Generate summary ──
        resume_summary = generate_resume_summary(
            contact_info["name"], resume_skills, has_experience,
            has_education, match_percentage, ats_score
        )
        
        # ── Word frequency for charts ──
        word_freq = get_word_frequency(resume_text, top_n=15)
        
        st.success("✅ Analysis complete! Scroll down to view your results.")
        st.markdown("<br>", unsafe_allow_html=True)
        
        # ═══════════════════════════════════════════
        # RESULTS SECTION
        # ═══════════════════════════════════════════
        
        # ── Top Metrics Row ──
        st.markdown("""
        <div class="section-header">
            <div class="section-dot"></div>
            <h2>Analysis Results</h2>
        </div>
        """, unsafe_allow_html=True)
        
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.markdown(render_metric_card(f"{ats_score}/100", "ATS Score"), unsafe_allow_html=True)
        with m2:
            st.markdown(render_metric_card(f"{match_percentage:.1f}%", "Job Match"), unsafe_allow_html=True)
        with m3:
            st.markdown(render_metric_card(f"{len(matched_skills)}", "Skills Matched"), unsafe_allow_html=True)
        with m4:
            st.markdown(render_metric_card(f"{len(missing_skills)}", "Skills Missing"), unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # ── Tabs for result sections ──
        tab1, tab2, tab3, tab4 = st.tabs([
            "🎯 ATS Score & Profile",
            "🔍 Skill Analysis",
            "💡 Recommendations",
            "📝 Summary"
        ])
        
        # ─ TAB 1: ATS Score & Profile ─
        with tab1:
            col_gauge, col_profile = st.columns([1, 1], gap="large")
            
            with col_gauge:
                # ATS Gauge
                fig_gauge = create_ats_gauge(ats_score)
                st.plotly_chart(fig_gauge, use_container_width=True, config={"displayModeBar": False})
                
                # ATS Rating Banner
                st.markdown(f"""
                <div style="text-align:center; background:rgba({
                    '0,200,150' if ats_score >= 70 else '255,183,0' if ats_score >= 40 else '255,107,107'
                },0.1); border:1px solid rgba({
                    '0,200,150' if ats_score >= 70 else '255,183,0' if ats_score >= 40 else '255,107,107'
                },0.3); border-radius:12px; padding:16px; margin-top:-10px;">
                    <div style="font-size:1.5rem; font-weight:700; color:{ats_color};">{ats_label}</div>
                    <div style="font-size:0.8rem; color:#6B7280; margin-top:4px;">ATS Compatibility Rating</div>
                </div>
                """, unsafe_allow_html=True)
                
                # Score Breakdown
                st.markdown("<br>**Score Breakdown**", unsafe_allow_html=True)
                for comp, val in ats_result["components"].items():
                    raw_val = ats_result["raw_scores"]
                    st.markdown(f"""
                    <div style="display:flex; justify-content:space-between; font-size:0.82rem; 
                         color:#9CA3AF; margin-bottom:2px;">
                        <span>{comp}</span>
                        <span style="color:#a78bfa;">{val:.1f} pts</span>
                    </div>
                    {render_progress_bar(val / 0.40 if '40' in comp else val / 0.20 if '20' in comp else val / 0.10)}
                    """, unsafe_allow_html=True)
            
            with col_profile:
                # Contact Info
                st.markdown("**👤 Detected Contact Info**")
                st.markdown(f"""
                <div class="info-panel">
                    <div class="info-row">
                        <span class="info-label">Name</span>
                        <span class="info-value">{contact_info['name']}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">Email</span>
                        <span class="info-value">{contact_info['email']}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">Phone</span>
                        <span class="info-value">{contact_info['phone']}</span>
                    </div>
                    <div class="info-row">
                        <span class="info-label">LinkedIn</span>
                        <span class="info-value">{contact_info['linkedin']}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Section Detection
                st.markdown("**📋 Resume Sections Detected**")
                section_labels = {
                    "summary": "Professional Summary",
                    "experience": "Work Experience",
                    "education": "Education",
                    "skills": "Skills Section",
                    "projects": "Projects",
                    "certifications": "Certifications"
                }
                html_checks = ""
                for key, label in section_labels.items():
                    html_checks += render_section_check(label, sections.get(key, False))
                st.markdown(f'<div class="info-panel">{html_checks}</div>', unsafe_allow_html=True)
                
                # Keyword Match %
                st.markdown(f"""
                **🔗 Keyword Overlap: {keyword_density:.1f}%**
                {render_progress_bar(keyword_density)}
                **📎 Job Match: {match_percentage:.1f}%**
                {render_progress_bar(match_percentage)}
                """, unsafe_allow_html=True)
        
        # ─ TAB 2: Skill Analysis ─
        with tab2:
            col_found, col_missing = st.columns([1, 1], gap="large")
            
            with col_found:
                st.markdown(f"**✅ Skills Found in Resume** ({len(resume_skills)})")
                if resume_skills:
                    st.markdown(render_skill_tags(resume_skills, "skill-tag-found"), unsafe_allow_html=True)
                else:
                    st.info("No recognizable skills detected. Consider adding a skills section.")
                
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown(f"**✅ Skills Matching Job Description** ({len(matched_skills)})")
                if matched_skills:
                    st.markdown(render_skill_tags(matched_skills, "skill-tag-neutral"), unsafe_allow_html=True)
                else:
                    st.warning("No matching skills found between resume and job description.")
            
            with col_missing:
                st.markdown(f"**❌ Missing Skills from JD** ({len(missing_skills)})")
                if missing_skills:
                    st.markdown(render_skill_tags(missing_skills, "skill-tag-missing"), unsafe_allow_html=True)
                else:
                    st.success("🎉 No skill gaps detected! Your resume covers all JD skills.")
                
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown(f"**🔑 Common Keywords** (Top {len(common_keywords[:10])})")
                if common_keywords:
                    kw_list = [kw for kw, _ in common_keywords[:10]]
                    st.markdown(render_skill_tags(kw_list, "skill-tag-neutral"), unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Skill match donut chart
            col_donut, col_bar = st.columns([1, 1])
            with col_donut:
                st.plotly_chart(
                    create_skill_match_donut(len(matched_skills), len(missing_skills)),
                    use_container_width=True,
                    config={"displayModeBar": False}
                )
            with col_bar:
                st.plotly_chart(
                    create_skills_bar_chart(resume_skills_data["category_counts"]),
                    use_container_width=True,
                    config={"displayModeBar": False}
                )
        
        # ─ TAB 3: Recommendations ─
        with tab3:
            st.markdown(f"**{len(recommendations)} Personalized Recommendations**")
            st.markdown("<br>", unsafe_allow_html=True)
            for rec in recommendations:
                st.markdown(render_rec_card(rec), unsafe_allow_html=True)
        
        # ─ TAB 4: Summary ─
        with tab4:
            st.markdown("**🤖 AI-Generated Resume Summary**")
            st.markdown(f"""
            <div class="summary-card">
                <div class="summary-text">{resume_summary}</div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<br>**📊 Quick Stats**", unsafe_allow_html=True)
            
            q1, q2, q3 = st.columns(3)
            with q1:
                wc = len(resume_text.split())
                st.markdown(render_metric_card(wc, "Word Count"), unsafe_allow_html=True)
            with q2:
                st.markdown(render_metric_card(len(resume_skills), "Skills Found"), unsafe_allow_html=True)
            with q3:
                st.markdown(render_metric_card(f"{match_percentage:.0f}%", "Match Score"), unsafe_allow_html=True)
            
            st.markdown("<br>**🔤 Top Resume Keywords**", unsafe_allow_html=True)
            st.plotly_chart(
                create_keyword_frequency_chart(word_freq),
                use_container_width=True,
                config={"displayModeBar": False}
            )
    
    else:
        # ── Placeholder state before analysis ──
        st.markdown("""
        <div style="text-align:center; padding: 60px 20px; color:#374151;">
            <div style="font-size:3rem; margin-bottom:16px;">📋</div>
            <div style="font-size:1rem; color:#6B7280;">
                Upload your resume and paste a job description above, then click <strong style="color:#a78bfa">Analyze Resume</strong> to get started.
            </div>
        </div>
        """, unsafe_allow_html=True)


# ─── ANALYTICS PAGE ──────────────────────────────────────────────────────────

def render_analytics():
    """Analytics dashboard page (prompts user to run analysis first)."""
    st.markdown("""
    <div class="section-header">
        <div class="section-dot"></div>
        <h2>Analytics Dashboard</h2>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div style="background:rgba(108,99,255,0.07); border:1px solid rgba(108,99,255,0.2); 
         border-radius:14px; padding:30px; text-align:center; margin-bottom:24px;">
        <div style="font-size:2rem; margin-bottom:12px;">📊</div>
        <div style="font-size:1rem; color:#9CA3AF; line-height:1.7;">
            Run a resume analysis first to populate the analytics dashboard.<br>
            Go to <strong style="color:#a78bfa;">Resume Analysis</strong> → upload resume → analyze.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # ── Demo / Sample Charts ──
    st.markdown("**Sample Analytics Preview:**")
    
    c1, c2 = st.columns(2)
    with c1:
        sample_cats = {"Programming": 4, "AI/ML": 3, "Data": 2, "Cloud": 2, "DevOps": 1}
        st.plotly_chart(create_skills_bar_chart(sample_cats), use_container_width=True, config={"displayModeBar": False})
    with c2:
        st.plotly_chart(create_skill_match_donut(7, 4), use_container_width=True, config={"displayModeBar": False})
    
    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(create_ats_gauge(72), use_container_width=True, config={"displayModeBar": False})
    with c4:
        sample_kw = {"python": 8, "machine": 6, "learning": 6, "data": 5, "analysis": 4, "model": 4, "sql": 3, "api": 3}
        st.plotly_chart(create_keyword_frequency_chart(sample_kw), use_container_width=True, config={"displayModeBar": False})


# ─── ABOUT PAGE ──────────────────────────────────────────────────────────────

def render_about():
    """About page with methodology and stack information."""
    st.markdown("""
    <div class="section-header">
        <div class="section-dot"></div>
        <h2>About This Tool</h2>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="summary-card" style="margin-bottom:24px;">
        <div class="summary-text">
            AI Resume Analyzer is an open-source tool that simulates how Applicant Tracking Systems (ATS) 
            evaluate resumes. It uses NLP techniques including TF-IDF vectorization and cosine similarity 
            to provide quantified, actionable feedback to help candidates optimize their resumes before 
            applying to jobs.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col_tech, col_method = st.columns(2)
    
    with col_tech:
        st.markdown("**🛠️ Tech Stack**")
        stack = [
            ("Python", "Core language"),
            ("Streamlit", "Web framework"),
            ("scikit-learn", "TF-IDF & cosine similarity"),
            ("NLTK", "Text preprocessing"),
            ("pdfplumber / PyPDF2", "PDF extraction"),
            ("Plotly", "Interactive charts"),
            ("Pandas / NumPy", "Data processing"),
        ]
        for tech, desc in stack:
            st.markdown(f"""
            <div class="info-row" style="padding:10px 0; border-bottom:1px solid rgba(255,255,255,0.04);">
                <span style="font-size:0.85rem; color:#a78bfa; font-weight:600;">{tech}</span>
                <span style="font-size:0.8rem; color:#6B7280;">{desc}</span>
            </div>
            """, unsafe_allow_html=True)
    
    with col_method:
        st.markdown("**📐 ATS Score Formula**")
        st.markdown("""
        <div class="info-panel">
            <div style="font-family:'JetBrains Mono',monospace; font-size:0.82rem; color:#a78bfa; line-height:2;">
                ATS Score =<br>
                &nbsp;&nbsp;(Skill Match × 0.40)<br>
                &nbsp;&nbsp;+ (Keyword Density × 0.20)<br>
                &nbsp;&nbsp;+ (Experience × 0.20)<br>
                &nbsp;&nbsp;+ (Projects × 0.10)<br>
                &nbsp;&nbsp;+ (Education × 0.10)
            </div>
        </div>
        <div style="margin-top:16px;">
            <div style="font-size:0.82rem; color:#e0e0e0; margin-bottom:8px; font-weight:600;">Score Ranges:</div>
            <div class="info-row"><span class="info-label">🟢 70–100</span><span class="info-value">Excellent — ATS-ready</span></div>
            <div class="info-row"><span class="info-label">🟡 40–69</span><span class="info-value">Average — needs work</span></div>
            <div class="info-row"><span class="info-label">🔴 0–39</span><span class="info-value">Poor — major gaps</span></div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>**📁 Project Structure**", unsafe_allow_html=True)
    st.code("""
AI-Resume-Analyzer/
├── app.py                    # Main Streamlit application
├── requirements.txt          # Python dependencies
├── skills.csv                # Skills database (~90 skills)
├── modules/
│   ├── pdf_reader.py         # PDF text extraction + contact parsing
│   ├── preprocess.py         # Text cleaning & tokenization
│   ├── skill_extractor.py    # Skill matching from database
│   ├── ats_calculator.py     # Weighted ATS score computation
│   ├── matcher.py            # TF-IDF cosine similarity
│   ├── recommendations.py    # Suggestion generation engine
│   └── visualization.py      # Plotly chart builders
    """, language="text")


# ─── MAIN ROUTER ─────────────────────────────────────────────────────────────

def main():
    """Entry point — load CSS, render sidebar, route to correct page."""
    
    # Load custom CSS
    load_css()
    
    # Render sidebar and get selected page
    page = render_sidebar()
    
    # Handle session state navigation from buttons
    if "nav_page" in st.session_state:
        page = st.session_state.pop("nav_page")
    
    # Route to the selected page
    if "Home" in page:
        render_home()
    elif "Resume Analysis" in page:
        render_analysis()
    elif "Analytics" in page:
        render_analytics()
    elif "About" in page:
        render_about()


if __name__ == "__main__":
    main()
