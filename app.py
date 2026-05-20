# app.py  —  AI Resume Analyzer & ATS Checker
# Run: streamlit run app.py

import streamlit as st
import time, io, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.pdf_reader       import extract_text_from_pdf, extract_contact_info, detect_sections
from modules.preprocess        import preprocess_text, get_word_frequency
from modules.skill_extractor   import load_skills_db, extract_skills, get_missing_skills, get_matched_skills, calculate_skill_match_score
from modules.ats_calculator    import check_education_presence, check_experience_presence, check_projects_presence, calculate_keyword_density, calculate_ats_score, get_ats_rating
from modules.matcher           import compute_similarity, get_common_keywords, get_unique_job_keywords
from modules.recommendations   import generate_recommendations, generate_resume_summary
from modules.visualization     import create_ats_gauge, create_skill_match_donut, create_skills_bar_chart, create_keyword_frequency_chart, create_score_breakdown_radar
from modules.report_generator  import generate_pdf_report

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="AI Resume Analyzer", page_icon="⚡",
                   layout="wide", initial_sidebar_state="expanded")

# ── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
html,[class*="css"]{font-family:'Space Grotesk',sans-serif;}
.stApp{background:#080B14;color:#E0E0E0;}
#MainMenu,footer,header{visibility:hidden;}
.stDeployButton{display:none;}

/* Sidebar */
[data-testid="stSidebar"]{background:#0D1117!important;border-right:1px solid rgba(108,99,255,.2);}

/* Hero */
.hero{background:linear-gradient(135deg,#0F0C29,#302B63,#24243E);border-radius:20px;padding:56px 40px;
  text-align:center;border:1px solid rgba(108,99,255,.3);position:relative;overflow:hidden;margin-bottom:28px;}
.hero::before{content:'';position:absolute;top:-50%;left:-50%;width:200%;height:200%;
  background:radial-gradient(ellipse,rgba(108,99,255,.15) 0%,transparent 70%);
  animation:pulse 4s ease-in-out infinite;}
@keyframes pulse{0%,100%{opacity:.5;transform:scale(1);}50%{opacity:1;transform:scale(1.05);}}
.hero-badge{display:inline-block;background:rgba(108,99,255,.2);border:1px solid rgba(108,99,255,.5);
  color:#a78bfa;padding:5px 18px;border-radius:50px;font-size:.75rem;font-weight:600;
  letter-spacing:2px;text-transform:uppercase;margin-bottom:18px;}
.hero-title{font-size:clamp(1.8rem,4vw,3rem);font-weight:700;
  background:linear-gradient(135deg,#fff 0%,#a78bfa 50%,#4CC9F0 100%);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
  line-height:1.2;margin-bottom:14px;}
.hero-sub{color:#9CA3AF;font-size:1rem;max-width:560px;margin:0 auto 26px;line-height:1.6;}

/* Feature cards */
.fgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin:20px 0;}
.fcard{background:rgba(255,255,255,.03);border:1px solid rgba(108,99,255,.2);border-radius:14px;
  padding:22px 18px;transition:all .3s;backdrop-filter:blur(10px);}
.fcard:hover{border-color:rgba(108,99,255,.6);background:rgba(108,99,255,.08);transform:translateY(-3px);}
.fcard-icon{font-size:1.7rem;margin-bottom:8px;display:block;}
.fcard-t{font-size:.9rem;font-weight:600;color:#e0e0e0;margin-bottom:5px;}
.fcard-d{font-size:.78rem;color:#6B7280;line-height:1.5;}

/* Section header */
.sec-hdr{display:flex;align-items:center;gap:10px;margin-bottom:18px;
  padding-bottom:11px;border-bottom:1px solid rgba(255,255,255,.06);}
.sec-hdr h2{font-size:1.25rem;font-weight:600;color:#e0e0e0;margin:0;}
.sec-dot{width:8px;height:8px;border-radius:50%;background:#6C63FF;}

/* Upload */
[data-testid="stFileUploader"]{background:rgba(108,99,255,.05)!important;
  border:2px dashed rgba(108,99,255,.35)!important;border-radius:14px!important;}
[data-testid="stFileUploader"]:hover{border-color:rgba(108,99,255,.7)!important;}

/* Textarea */
.stTextArea textarea{background:rgba(255,255,255,.03)!important;
  border:1px solid rgba(108,99,255,.25)!important;border-radius:12px!important;
  color:#e0e0e0!important;font-family:'Space Grotesk',sans-serif!important;}
.stTextArea textarea:focus{border-color:rgba(108,99,255,.7)!important;}

/* Buttons */
.stButton>button{background:linear-gradient(135deg,#6C63FF,#4CC9F0)!important;
  color:#fff!important;border:none!important;border-radius:10px!important;
  font-weight:600!important;font-family:'Space Grotesk',sans-serif!important;
  transition:all .3s!important;padding:.6rem 1.5rem!important;}
.stButton>button:hover{opacity:.9!important;transform:translateY(-2px)!important;
  box-shadow:0 8px 20px rgba(108,99,255,.35)!important;}

/* Download button */
.stDownloadButton>button{background:rgba(0,200,150,.15)!important;color:#00C896!important;
  border:1px solid rgba(0,200,150,.4)!important;border-radius:10px!important;
  font-weight:600!important;font-family:'Space Grotesk',sans-serif!important;
  transition:all .3s!important;}
.stDownloadButton>button:hover{background:rgba(0,200,150,.25)!important;transform:translateY(-2px)!important;}

/* Metric card */
.mcard{background:linear-gradient(135deg,rgba(108,99,255,.12),rgba(76,201,240,.06));
  border:1px solid rgba(108,99,255,.25);border-radius:16px;padding:22px 18px;
  text-align:center;position:relative;overflow:hidden;}
.mcard::before{content:'';position:absolute;top:0;left:0;right:0;height:3px;
  background:linear-gradient(90deg,#6C63FF,#4CC9F0);}
.mcard-v{font-size:2.2rem;font-weight:700;
  background:linear-gradient(135deg,#a78bfa,#4CC9F0);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;line-height:1;}
.mcard-l{font-size:.75rem;color:#6B7280;font-weight:500;letter-spacing:1px;text-transform:uppercase;margin-top:4px;}

/* Info panel */
.ipanel{background:rgba(255,255,255,.02);border:1px solid rgba(255,255,255,.07);
  border-radius:14px;padding:18px;margin-bottom:14px;}
.irow{display:flex;justify-content:space-between;align-items:center;
  padding:7px 0;border-bottom:1px solid rgba(255,255,255,.04);}
.irow:last-child{border-bottom:none;}
.ilbl{font-size:.78rem;color:#6B7280;font-weight:500;}
.ival{font-size:.83rem;color:#e0e0e0;font-weight:500;}

/* Skill tags */
.tags{display:flex;flex-wrap:wrap;gap:7px;margin:10px 0;}
.tag{padding:4px 11px;border-radius:50px;font-size:.76rem;font-weight:500;}
.tag-ok{background:rgba(0,200,150,.13);border:1px solid rgba(0,200,150,.35);color:#00C896;}
.tag-miss{background:rgba(255,107,107,.1);border:1px solid rgba(255,107,107,.28);color:#FF6B6B;}
.tag-neu{background:rgba(108,99,255,.13);border:1px solid rgba(108,99,255,.28);color:#a78bfa;}

/* Rec card */
.rcard{background:rgba(255,255,255,.02);border-left:4px solid;border-radius:0 12px 12px 0;
  padding:14px 18px;margin-bottom:10px;transition:transform .2s;}
.rcard:hover{transform:translateX(4px);}
.rcard-crit{border-left-color:#FF6B6B;}
.rcard-high{border-left-color:#FFB700;}
.rcard-med{border-left-color:#4CC9F0;}
.rcard-low{border-left-color:#00C896;}
.rtitle{font-size:.88rem;font-weight:600;color:#e0e0e0;margin-bottom:5px;}
.rdesc{font-size:.8rem;color:#9CA3AF;line-height:1.6;}
.rbadge{display:inline-block;font-size:.67rem;font-weight:600;padding:2px 9px;
  border-radius:50px;margin-bottom:6px;text-transform:uppercase;letter-spacing:.8px;}
.bc{background:rgba(255,107,107,.18);color:#FF6B6B;}
.bh{background:rgba(255,183,0,.18);color:#FFB700;}
.bm{background:rgba(76,201,240,.18);color:#4CC9F0;}
.bl{background:rgba(0,200,150,.18);color:#00C896;}

/* Summary card */
.sumcard{background:linear-gradient(135deg,rgba(108,99,255,.1),rgba(76,201,240,.05));
  border:1px solid rgba(108,99,255,.25);border-radius:16px;padding:26px 22px;
  position:relative;overflow:hidden;}
.sumcard::after{content:'"';position:absolute;top:-10px;right:18px;font-size:7rem;
  color:rgba(108,99,255,.1);font-family:Georgia,serif;line-height:1;}
.sumtxt{font-size:.97rem;color:#d0d0d0;line-height:1.8;font-style:italic;}

/* Section checks */
.schk{display:flex;align-items:center;gap:8px;padding:7px 0;
  font-size:.83rem;border-bottom:1px solid rgba(255,255,255,.04);}
.cy{color:#00C896;}.cn{color:#FF6B6B;}

/* Progress */
.prog{background:rgba(255,255,255,.06);border-radius:50px;height:7px;margin:5px 0 14px;overflow:hidden;}
.progf{height:100%;border-radius:50px;background:linear-gradient(90deg,#6C63FF,#4CC9F0);}

/* Tabs */
.stTabs [data-baseweb="tab-list"]{background:rgba(255,255,255,.02);border-radius:12px;
  gap:4px;padding:4px;border:1px solid rgba(255,255,255,.06);}
.stTabs [data-baseweb="tab"]{background:transparent;color:#9CA3AF;border-radius:10px;
  font-weight:500;font-family:'Space Grotesk',sans-serif;font-size:.88rem;padding:7px 16px;}
.stTabs [aria-selected="true"]{background:rgba(108,99,255,.25)!important;color:#a78bfa!important;}

/* Context banner (analytics) */
.ctx-banner{background:rgba(108,99,255,.07);border:1px solid rgba(108,99,255,.22);
  border-radius:14px;padding:18px 22px;margin-bottom:22px;display:flex;
  align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;}
.ctx-file{font-size:1rem;font-weight:600;color:#e0e0e0;}
.ctx-meta{font-size:.8rem;color:#6B7280;}
.ctx-score{font-size:1.4rem;font-weight:700;color:#a78bfa;}

hr{border-color:rgba(255,255,255,.06)!important;}
::-webkit-scrollbar{width:6px;}
::-webkit-scrollbar-track{background:#080B14;}
::-webkit-scrollbar-thumb{background:rgba(108,99,255,.4);border-radius:3px;}
</style>
""", unsafe_allow_html=True)

# ── Helpers ──────────────────────────────────────────────────────────────────

def mc(val, lbl):
    return f'<div class="mcard"><div class="mcard-v">{val}</div><div class="mcard-l">{lbl}</div></div>'

def tags_html(skills, cls):
    return '<div class="tags">' + ''.join(f'<span class="tag {cls}">{s}</span>' for s in skills) + '</div>'

def prog(pct):
    return f'<div class="prog"><div class="progf" style="width:{min(pct,100):.1f}%"></div></div>'

def rec_html(r):
    cm = {"Critical":"rcard-crit bc","High":"rcard-high bh","Medium":"rcard-med bm","Low":"rcard-low bl"}
    cc, bc = cm.get(r["priority"],"rcard-low bl").split()
    return (f'<div class="rcard {cc}"><span class="rbadge {bc}">{r["icon"]} {r["priority"]}</span>'
            f'<div class="rtitle">{r["title"]}</div><div class="rdesc">{r["description"]}</div></div>')

def sec_chk(lbl, ok):
    return (f'<div class="schk"><span class="{"cy" if ok else "cn"}">{"✓" if ok else "✗"}</span>'
            f'<span style="color:#ccc;">{lbl}</span></div>')


# ── Sidebar ───────────────────────────────────────────────────────────────────
def sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center;padding:18px 0 26px;">
          <div style="font-size:2.2rem;margin-bottom:6px;">⚡</div>
          <div style="font-size:1.05rem;font-weight:700;color:#e0e0e0;">ResumeAI</div>
          <div style="font-size:.72rem;color:#6B7280;letter-spacing:1.5px;text-transform:uppercase;">ATS Analyzer</div>
        </div><hr style="margin-bottom:18px;">
        """, unsafe_allow_html=True)

        page = st.radio("nav", ["🏠  Home", "📄  Resume Analysis", "📊  Analytics"],
                        label_visibility="collapsed")

        # Show "results ready" indicator
        if st.session_state.get("analysis_done"):
            fname = st.session_state.get("resume_filename","resume.pdf")
            score = st.session_state.get("ats_score", 0)
            col = "#00C896" if score>=70 else "#FFB700" if score>=40 else "#FF6B6B"
            st.markdown(f"""
            <div style="background:rgba(0,200,150,.07);border:1px solid rgba(0,200,150,.25);
                 border-radius:10px;padding:12px 14px;margin-top:16px;">
              <div style="font-size:.72rem;color:#00C896;font-weight:600;letter-spacing:1px;
                   text-transform:uppercase;margin-bottom:6px;">✓ Analysis Ready</div>
              <div style="font-size:.8rem;color:#e0e0e0;margin-bottom:4px;
                   overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">{fname}</div>
              <div style="font-size:1.2rem;font-weight:700;color:{col};">{score}/100 ATS</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div style="background:rgba(108,99,255,.08);border:1px solid rgba(108,99,255,.2);
             border-radius:10px;padding:13px;">
          <div style="font-size:.75rem;color:#a78bfa;font-weight:600;margin-bottom:7px;
               letter-spacing:1px;text-transform:uppercase;">💡 Pro Tips</div>
          <div style="font-size:.73rem;color:#6B7280;line-height:1.7;">
            · ATS score ≥ 70 is ideal<br>· Mirror JD keywords naturally<br>
            · Quantify achievements<br>· Use standard section names
          </div>
        </div>
        <div style="font-size:.7rem;color:#374151;text-align:center;margin-top:16px;">
          Built with Streamlit · Powered by ML
        </div>
        """, unsafe_allow_html=True)

    return page


# ── HOME ──────────────────────────────────────────────────────────────────────
def home():
    st.markdown("""
    <div class="hero">
      <div class="hero-badge">✦ AI-Powered · ATS Optimized</div>
      <div class="hero-title">Analyze Your Resume<br>Like an ATS System</div>
      <div class="hero-sub">Get instant ATS score, skill gap analysis, and personalized
        recommendations to land more interviews.</div>
    </div>
    <div class="fgrid">
      <div class="fcard"><span class="fcard-icon">🎯</span>
        <div class="fcard-t">ATS Score</div>
        <div class="fcard-d">Weighted 5-factor compatibility score out of 100.</div></div>
      <div class="fcard"><span class="fcard-icon">🔍</span>
        <div class="fcard-t">Skill Gap Detection</div>
        <div class="fcard-d">Find skills required by the JD missing from your resume.</div></div>
      <div class="fcard"><span class="fcard-icon">📈</span>
        <div class="fcard-t">Job Match %</div>
        <div class="fcard-d">TF-IDF + Cosine Similarity measures content alignment.</div></div>
      <div class="fcard"><span class="fcard-icon">💡</span>
        <div class="fcard-t">Smart Suggestions</div>
        <div class="fcard-d">Priority-sorted, actionable improvement recommendations.</div></div>
      <div class="fcard"><span class="fcard-icon">📊</span>
        <div class="fcard-t">Visual Analytics</div>
        <div class="fcard-d">Interactive charts: skill breakdown, keyword freq, radar.</div></div>
      <div class="fcard"><span class="fcard-icon">📥</span>
        <div class="fcard-t">PDF Report</div>
        <div class="fcard-d">Download a full styled PDF report of your analysis.</div></div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    _, c, _ = st.columns([2,1,2])
    with c:
        if st.button("🚀  Start Analysis", use_container_width=True):
            st.session_state["go_page"] = "📄  Resume Analysis"
            st.rerun()
    st.markdown("<br>", unsafe_allow_html=True)
    c1,c2,c3,c4 = st.columns(4)
    for col, (v,l) in zip([c1,c2,c3,c4],[("90+","Skills in DB"),("5","ATS Factors"),("TF-IDF","ML Engine"),("Free","No Login")]):
        with col: st.markdown(mc(v,l), unsafe_allow_html=True)


# ── RUN ANALYSIS (shared logic) ───────────────────────────────────────────────
def run_analysis(uploaded_file, job_description):
    """Extract, process and store all analysis results in session state."""
    skills_df = load_skills_db()

    with st.spinner("📖 Extracting text from PDF…"):
        uploaded_file.seek(0)
        resume_text = extract_text_from_pdf(uploaded_file)
        time.sleep(0.2)

    if not resume_text.strip():
        st.error("❌ Could not extract text. Please use a text-based (non-scanned) PDF.")
        return False

    with st.spinner("🔍 Extracting skills & contact info…"):
        contact_info   = extract_contact_info(resume_text)
        sections       = detect_sections(resume_text)
        res_sk         = extract_skills(resume_text, skills_df)
        jd_sk          = extract_skills(job_description, skills_df)
        resume_skills  = res_sk["found_skills"]
        job_skills     = jd_sk["found_skills"]
        matched        = get_matched_skills(resume_skills, job_skills)
        missing        = get_missing_skills(resume_skills, job_skills)
        skill_score    = calculate_skill_match_score(resume_skills, job_skills)
        time.sleep(0.2)

    with st.spinner("🧮 Computing similarity…"):
        match_pct      = compute_similarity(resume_text, job_description)
        common_kw      = get_common_keywords(resume_text, job_description)
        missing_kw     = get_unique_job_keywords(resume_text, job_description)
        time.sleep(0.2)

    with st.spinner("📊 Calculating ATS score…"):
        has_edu  = check_education_presence(resume_text)
        has_exp  = check_experience_presence(resume_text)
        has_proj = check_projects_presence(resume_text)
        kd       = calculate_keyword_density(resume_text, job_description)
        ats_res  = calculate_ats_score(skill_score, kd, has_edu, has_exp, has_proj)
        ats_score, (ats_lbl, ats_col) = ats_res["ats_score"], get_ats_rating(ats_res["ats_score"])
        time.sleep(0.1)

    recs    = generate_recommendations(ats_score, skill_score, match_pct, missing,
                has_edu, has_exp, has_proj, sections.get("summary",False), missing_kw, resume_text)
    summary = generate_resume_summary(contact_info["name"], resume_skills, has_exp,
                has_edu, match_pct, ats_score)
    wfreq   = get_word_frequency(resume_text, 15)

    # ── Store everything in session state ──
    d = st.session_state
    d["analysis_done"]    = True
    d["resume_filename"]  = uploaded_file.name
    d["resume_text"]      = resume_text
    d["job_description"]  = job_description
    d["contact_info"]     = contact_info
    d["sections"]         = sections
    d["resume_skills"]    = resume_skills
    d["job_skills"]       = job_skills
    d["matched_skills"]   = matched
    d["missing_skills"]   = missing
    d["skill_score"]      = skill_score
    d["match_pct"]        = match_pct
    d["common_kw"]        = common_kw
    d["missing_kw"]       = missing_kw
    d["kd"]               = kd
    d["ats_result"]       = ats_res
    d["ats_score"]        = ats_score
    d["ats_label"]        = ats_lbl
    d["ats_color"]        = ats_col
    d["has_edu"]          = has_edu
    d["has_exp"]          = has_exp
    d["has_proj"]         = has_proj
    d["recommendations"]  = recs
    d["resume_summary"]   = summary
    d["word_freq"]        = wfreq
    d["res_cat_counts"]   = res_sk["category_counts"]
    return True


# ── RESULTS DISPLAY (shared between Analysis + Analytics) ─────────────────────
def show_results():
    d = st.session_state
    ats_score    = d["ats_score"]
    match_pct    = d["match_pct"]
    matched      = d["matched_skills"]
    missing      = d["missing_skills"]
    ats_res      = d["ats_result"]
    ats_col      = d["ats_color"]
    ats_lbl      = d["ats_label"]
    contact_info = d["contact_info"]
    sections     = d["sections"]
    resume_skills= d["resume_skills"]
    job_skills   = d["job_skills"]
    common_kw    = d["common_kw"]
    missing_kw   = d["missing_kw"]
    recs         = d["recommendations"]
    summary      = d["resume_summary"]
    wfreq        = d["word_freq"]
    kd           = d["kd"]
    cat_counts   = d["res_cat_counts"]

    # Top metrics
    m1,m2,m3,m4 = st.columns(4)
    with m1: st.markdown(mc(f"{ats_score}/100","ATS Score"), unsafe_allow_html=True)
    with m2: st.markdown(mc(f"{match_pct:.1f}%","Job Match"), unsafe_allow_html=True)
    with m3: st.markdown(mc(str(len(matched)),"Skills Matched"), unsafe_allow_html=True)
    with m4: st.markdown(mc(str(len(missing)),"Skills Missing"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    tab1,tab2,tab3,tab4,tab5 = st.tabs([
        "🎯 ATS Score","🔍 Skills","📊 Charts","💡 Suggestions","📝 Summary"
    ])

    # ─ TAB 1: ATS ─
    with tab1:
        cL, cR = st.columns(2, gap="large")
        with cL:
            st.plotly_chart(create_ats_gauge(ats_score), use_container_width=True,
                            config={"displayModeBar":False})
            rgb = '0,200,150' if ats_score>=70 else '255,183,0' if ats_score>=40 else '255,107,107'
            st.markdown(f"""
            <div style="text-align:center;background:rgba({rgb},.1);border:1px solid rgba({rgb},.3);
                 border-radius:12px;padding:14px;margin-top:-8px;">
              <div style="font-size:1.4rem;font-weight:700;color:{ats_col};">{ats_lbl}</div>
              <div style="font-size:.78rem;color:#6B7280;margin-top:3px;">ATS Compatibility</div>
            </div>""", unsafe_allow_html=True)
            st.markdown("<br>**Score Breakdown**", unsafe_allow_html=True)
            weights = {"Skills Match":0.40,"Keyword Density":0.20,"Experience":0.20,
                       "Projects":0.10,"Education":0.10}
            for lbl, pts in ats_res["components"].items():
                clean = lbl.split(" (")[0]
                w = weights.get(clean, 0.20)
                raw = pts/w if w else 0
                st.markdown(f"""
                <div style="display:flex;justify-content:space-between;font-size:.8rem;
                     color:#9CA3AF;margin-bottom:2px;">
                  <span>{lbl}</span><span style="color:#a78bfa;">{pts:.1f} pts</span></div>
                {prog(raw)}""", unsafe_allow_html=True)

        with cR:
            st.markdown("**👤 Contact Info**")
            st.markdown(f"""
            <div class="ipanel">
              <div class="irow"><span class="ilbl">Name</span><span class="ival">{contact_info['name']}</span></div>
              <div class="irow"><span class="ilbl">Email</span><span class="ival">{contact_info['email']}</span></div>
              <div class="irow"><span class="ilbl">Phone</span><span class="ival">{contact_info['phone']}</span></div>
              <div class="irow"><span class="ilbl">LinkedIn</span><span class="ival">{contact_info['linkedin']}</span></div>
            </div>""", unsafe_allow_html=True)

            st.markdown("**📋 Sections Detected**")
            lmap = {"summary":"Professional Summary","experience":"Work Experience",
                    "education":"Education","skills":"Skills Section",
                    "projects":"Projects","certifications":"Certifications"}
            chks = "".join(sec_chk(lbl, sections.get(k,False)) for k,lbl in lmap.items())
            st.markdown(f'<div class="ipanel">{chks}</div>', unsafe_allow_html=True)

            st.markdown(f"""
            **🔗 Keyword Overlap: {kd:.1f}%**{prog(kd)}
            **📎 Job Match: {match_pct:.1f}%**{prog(match_pct)}
            """, unsafe_allow_html=True)

    # ─ TAB 2: Skills ─
    with tab2:
        cL, cR = st.columns(2, gap="large")
        with cL:
            st.markdown(f"**✅ Found in Resume ({len(resume_skills)})**")
            st.markdown(tags_html(resume_skills,"tag-ok") if resume_skills
                        else "<p style='color:#6B7280;font-size:.85rem;'>None detected.</p>",
                        unsafe_allow_html=True)
            st.markdown(f"<br>**✅ Matching JD ({len(matched)})**", unsafe_allow_html=True)
            st.markdown(tags_html(matched,"tag-neu") if matched
                        else "<p style='color:#6B7280;font-size:.85rem;'>No overlap.</p>",
                        unsafe_allow_html=True)
        with cR:
            st.markdown(f"**❌ Missing from JD ({len(missing)})**")
            st.markdown(tags_html(missing,"tag-miss") if missing
                        else "<p style='color:#00C896;font-size:.85rem;'>🎉 No skill gaps!</p>",
                        unsafe_allow_html=True)
            st.markdown(f"<br>**🔑 Common Keywords ({min(len(common_kw),10)})**", unsafe_allow_html=True)
            kws = [k for k,_ in common_kw[:10]]
            st.markdown(tags_html(kws,"tag-neu") if kws
                        else "<p style='color:#6B7280;font-size:.85rem;'>None found.</p>",
                        unsafe_allow_html=True)

    # ─ TAB 3: Charts ─
    with tab3:
        r1c1, r1c2 = st.columns(2)
        with r1c1:
            st.plotly_chart(create_skill_match_donut(len(matched), len(missing)),
                            use_container_width=True, config={"displayModeBar":False})
        with r1c2:
            st.plotly_chart(create_skills_bar_chart(cat_counts),
                            use_container_width=True, config={"displayModeBar":False})
        r2c1, r2c2 = st.columns(2)
        with r2c1:
            st.plotly_chart(create_keyword_frequency_chart(wfreq),
                            use_container_width=True, config={"displayModeBar":False})
        with r2c2:
            st.plotly_chart(create_score_breakdown_radar(ats_res["components"]),
                            use_container_width=True, config={"displayModeBar":False})

    # ─ TAB 4: Suggestions ─
    with tab4:
        st.markdown(f"**{len(recs)} Personalized Recommendations**")
        st.markdown("<br>", unsafe_allow_html=True)
        for r in recs:
            st.markdown(rec_html(r), unsafe_allow_html=True)

    # ─ TAB 5: Summary ─
    with tab5:
        st.markdown("**🤖 AI-Generated Summary**")
        st.markdown(f'<div class="sumcard"><div class="sumtxt">{summary}</div></div>',
                    unsafe_allow_html=True)
        st.markdown("<br>**Quick Stats**", unsafe_allow_html=True)
        q1,q2,q3 = st.columns(3)
        wc = len(d["resume_text"].split())
        with q1: st.markdown(mc(wc,"Word Count"), unsafe_allow_html=True)
        with q2: st.markdown(mc(len(resume_skills),"Skills Found"), unsafe_allow_html=True)
        with q3: st.markdown(mc(f"{match_pct:.0f}%","Match Score"), unsafe_allow_html=True)

    # ── PDF Download ──────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("---")
    dl_col, _, _ = st.columns([1, 2, 1])
    with dl_col:
        with st.spinner("Preparing PDF report…"):
            try:
                pdf_bytes = generate_pdf_report(
                    resume_filename = d["resume_filename"],
                    contact_info    = contact_info,
                    ats_result      = ats_res,
                    match_percentage= match_pct,
                    resume_skills   = resume_skills,
                    job_skills      = job_skills,
                    matched_skills  = matched,
                    missing_skills  = missing,
                    sections        = sections,
                    recommendations = recs,
                    resume_summary  = summary,
                    word_count      = wc if 'wc' in dir() else len(d["resume_text"].split()),
                )
                fname_clean = d["resume_filename"].replace(".pdf","").replace(" ","_")
                st.download_button(
                    label="📥  Download PDF Report",
                    data=pdf_bytes,
                    file_name=f"ATS_Report_{fname_clean}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            except Exception as e:
                st.warning(f"PDF generation unavailable: {e}")


# ── ANALYSIS PAGE ─────────────────────────────────────────────────────────────
def analysis_page():
    st.markdown("""
    <div class="sec-hdr"><div class="sec-dot"></div><h2>Resume Analysis</h2></div>
    """, unsafe_allow_html=True)

    cL, cR = st.columns(2, gap="large")
    with cL:
        st.markdown("**📄 Upload Resume (PDF)**")
        uploaded_file = st.file_uploader("Drop PDF", type=["pdf"],
                                         label_visibility="collapsed")
        if uploaded_file:
            st.markdown(f"""
            <div style="background:rgba(0,200,150,.1);border:1px solid rgba(0,200,150,.3);
                 border-radius:10px;padding:11px 15px;margin-top:8px;font-size:.83rem;color:#00C896;">
              ✓ <b>{uploaded_file.name}</b>
              <span style="color:#6B7280;margin-left:8px;">({round(uploaded_file.size/1024,1)} KB)</span>
            </div>""", unsafe_allow_html=True)

    with cR:
        st.markdown("**💼 Job Description**")
        jd = st.text_area("Paste JD", height=170,
                          placeholder="Paste the full job description here…",
                          label_visibility="collapsed")

    st.markdown("<br>", unsafe_allow_html=True)
    _, bc, _ = st.columns([2,1,2])
    with bc:
        go = st.button("⚡  Analyze Resume", use_container_width=True)

    st.markdown("---")

    if go:
        if not uploaded_file:
            st.error("⚠️ Please upload a PDF resume."); return
        if not jd.strip():
            st.error("⚠️ Please paste a job description."); return
        ok = run_analysis(uploaded_file, jd)
        if ok:
            st.success("✅ Analysis complete!")
            st.markdown("<br>", unsafe_allow_html=True)
            show_results()
    elif st.session_state.get("analysis_done"):
        # Show previous results if available
        fname = st.session_state.get("resume_filename","")
        st.markdown(f"""
        <div style="background:rgba(108,99,255,.07);border:1px solid rgba(108,99,255,.2);
             border-radius:12px;padding:14px 18px;margin-bottom:18px;font-size:.85rem;color:#9CA3AF;">
          Showing results for: <b style="color:#e0e0e0;">{fname}</b> — 
          upload a new resume above to re-analyze.
        </div>""", unsafe_allow_html=True)
        show_results()
    else:
        st.markdown("""
        <div style="text-align:center;padding:56px 20px;color:#374151;">
          <div style="font-size:2.8rem;margin-bottom:14px;">📋</div>
          <div style="font-size:.95rem;color:#6B7280;">
            Upload your resume and paste a job description, then click
            <b style="color:#a78bfa;">Analyze Resume</b>.
          </div>
        </div>""", unsafe_allow_html=True)


# ── ANALYTICS PAGE ────────────────────────────────────────────────────────────
def analytics_page():
    st.markdown("""
    <div class="sec-hdr"><div class="sec-dot"></div><h2>Analytics Dashboard</h2></div>
    """, unsafe_allow_html=True)

    if not st.session_state.get("analysis_done"):
        # No data yet — show prompt + sample charts
        st.markdown("""
        <div style="background:rgba(108,99,255,.07);border:1px solid rgba(108,99,255,.2);
             border-radius:14px;padding:28px;text-align:center;margin-bottom:22px;">
          <div style="font-size:1.8rem;margin-bottom:10px;">📊</div>
          <div style="font-size:.95rem;color:#9CA3AF;line-height:1.7;">
            No analysis run yet.<br>
            Go to <b style="color:#a78bfa;">Resume Analysis</b> → upload resume → click Analyze.
          </div>
        </div>""", unsafe_allow_html=True)
        st.markdown("**Sample Preview:**")
        c1,c2 = st.columns(2)
        with c1: st.plotly_chart(create_skills_bar_chart({"Programming":4,"AI/ML":3,"Data":2,"Cloud":2,"DevOps":1}),
                                 use_container_width=True, config={"displayModeBar":False})
        with c2: st.plotly_chart(create_skill_match_donut(7,4),
                                 use_container_width=True, config={"displayModeBar":False})
        c3,c4 = st.columns(2)
        with c3: st.plotly_chart(create_ats_gauge(72),
                                 use_container_width=True, config={"displayModeBar":False})
        with c4: st.plotly_chart(create_keyword_frequency_chart(
                    {"python":8,"machine":6,"learning":6,"data":5,"sql":3,"api":3}),
                    use_container_width=True, config={"displayModeBar":False})
        return

    # ── Context Banner ────────────────────────────────────────────────────
    d = st.session_state
    ats   = d["ats_score"]
    fname = d["resume_filename"]
    pct   = d["match_pct"]
    col   = "#00C896" if ats>=70 else "#FFB700" if ats>=40 else "#FF6B6B"
    lbl   = "Excellent" if ats>=70 else "Average" if ats>=40 else "Poor"

    # Context banner + Upload New Resume button side by side
    banner_col, btn_col = st.columns([3, 1])
    with banner_col:
        st.markdown(f"""
        <div class="ctx-banner">
          <div>
            <div style="font-size:.72rem;color:#6B7280;letter-spacing:1px;
                 text-transform:uppercase;margin-bottom:4px;">Analyzing</div>
            <div class="ctx-file">📄 {fname}</div>
            <div class="ctx-meta">Job Match: {pct:.1f}% &nbsp;·&nbsp; {len(d['matched_skills'])} skills matched
              &nbsp;·&nbsp; {len(d['missing_skills'])} missing</div>
          </div>
          <div style="text-align:right;">
            <div class="ctx-score" style="color:{col};">{ats}/100</div>
            <div style="font-size:.78rem;color:{col};font-weight:600;">{lbl}</div>
          </div>
        </div>""", unsafe_allow_html=True)

    with btn_col:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔄  Analyze New Resume", use_container_width=True):
            # Clear state and go to analysis page
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.session_state["go_page"] = "📄  Resume Analysis"
            st.rerun()

    # ── Charts ────────────────────────────────────────────────────────────
    r1c1, r1c2 = st.columns(2)
    with r1c1:
        st.plotly_chart(create_skill_match_donut(len(d["matched_skills"]), len(d["missing_skills"])),
                        use_container_width=True, config={"displayModeBar":False})
    with r1c2:
        st.plotly_chart(create_skills_bar_chart(d["res_cat_counts"]),
                        use_container_width=True, config={"displayModeBar":False})

    r2c1, r2c2 = st.columns(2)
    with r2c1:
        st.plotly_chart(create_keyword_frequency_chart(d["word_freq"]),
                        use_container_width=True, config={"displayModeBar":False})
    with r2c2:
        st.plotly_chart(create_score_breakdown_radar(d["ats_result"]["components"]),
                        use_container_width=True, config={"displayModeBar":False})

    r3c1, r3c2 = st.columns(2)
    with r3c1:
        st.plotly_chart(create_ats_gauge(ats),
                        use_container_width=True, config={"displayModeBar":False})
    with r3c2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown("**🔑 Missing Keywords**")
        mkw = d.get("missing_kw", [])
        st.markdown(tags_html(mkw[:12],"tag-miss") if mkw
                    else "<p style='color:#00C896;'>No critical keyword gaps.</p>",
                    unsafe_allow_html=True)
        st.markdown("<br>**✅ Common Keywords (Top 10)**", unsafe_allow_html=True)
        ckw = [k for k,_ in d.get("common_kw",[])[:10]]
        st.markdown(tags_html(ckw,"tag-neu") if ckw else "", unsafe_allow_html=True)

    # ── PDF Download ──────────────────────────────────────────────────────
    st.markdown("---")
    _, dc, _ = st.columns([2, 1, 2])
    with dc:
        try:
            pdf_bytes = generate_pdf_report(
                resume_filename  = fname,
                contact_info     = d["contact_info"],
                ats_result       = d["ats_result"],
                match_percentage = pct,
                resume_skills    = d["resume_skills"],
                job_skills       = d["job_skills"],
                matched_skills   = d["matched_skills"],
                missing_skills   = d["missing_skills"],
                sections         = d["sections"],
                recommendations  = d["recommendations"],
                resume_summary   = d["resume_summary"],
                word_count       = len(d["resume_text"].split()),
            )
            fname_clean = fname.replace(".pdf","").replace(" ","_")
            st.download_button(
                label="📥  Download PDF Report",
                data=pdf_bytes,
                file_name=f"ATS_Report_{fname_clean}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        except Exception as e:
            st.warning(f"PDF generation unavailable: {e}")


# ── MAIN ──────────────────────────────────────────────────────────────────────
def main():
    if "analysis_done" not in st.session_state:
        st.session_state["analysis_done"] = False

    page = sidebar()

    # Handle programmatic navigation
    if "go_page" in st.session_state:
        page = st.session_state.pop("go_page")

    if   "Home"     in page: home()
    elif "Analysis" in page: analysis_page()
    elif "Analytics"in page: analytics_page()


if __name__ == "__main__":
    main()
