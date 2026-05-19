import streamlit as st
import os
import pandas as pd
import plotly.express as px

# --- UPDATED IMPORTS FOR CLEAN ARCHITECTURE ---
# 1. Text Processing (PDF reading, cleaning)
from src.text_processing import get_raw_text, preprocess_text
# 2. Skill Extraction (spaCy EntityRuler)
from src.skill_extraction import SkillExtractor
# 3. Matching & Gap Analysis (TF-IDF, Cosine Similarity)
from src.matching_and_analysis import MatchingAndAnalysis
# 4. Analytics & Roadmap (Frequency counting)
from utils.analytics import calculate_skill_importance, get_actionable_roadmap
# 5. Report Generation (PDF/JSON)
from utils.report_generator import generate_pdf_report, generate_json_summary

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Resume Skill Gap Analyzer Pro",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    * { font-family: 'Inter', sans-serif; }
    .main { background-color: #fcfcfd; }
    
    .metric-card {
        background-color: #ffffff;
        padding: 24px;
        border-radius: 16px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
        border: 1px solid #f1f5f9;
        text-align: center;
    }
    
    .skill-tag {
        display: inline-block;
        padding: 6px 14px;
        margin: 4px;
        border-radius: 100px;
        font-size: 13px;
        font-weight: 500;
        transition: all 0.2s;
    }
    .skill-tag:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(0,0,0,0.05); }
    
    .matched { background-color: #ecfdf5; color: #059669; border: 1px solid #10b98133; }
    .missing { background-color: #fef2f2; color: #dc2626; border: 1px solid #ef444433; }
    
    .hero-container {
        padding: 40px 0;
        text-align: center;
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
        color: white;
        border-radius: 24px;
        margin-bottom: 30px;
    }
    
    .roadmap-section {
        background: white;
        padding: 20px;
        border-left: 4px solid #3b82f6;
        border-radius: 8px;
        margin-bottom: 15px;
    }
    </style>
""", unsafe_allow_html=True)

# --- RESOURCE INITIALIZATION ---
@st.cache_resource
def load_resources():
    """
    Loads machine learning models and dictionaries into memory once.
    This prevents reloading the spaCy model on every UI interaction.
    """
    skills_path = os.path.join("data", "skills.json")
    extractor = SkillExtractor(skills_path)
    matcher = MatchingAndAnalysis()
    return extractor, matcher

extractor, matcher = load_resources()

# --- UI COMPONENTS ---
def render_header():
    st.markdown("""
        <div class="hero-container">
            <h1 style='font-weight: 800; font-size: 2.8rem; margin-bottom: 0px;'>Resume Skill Gap Analyzer <span style='font-size: 1.2rem; vertical-align: middle; opacity: 0.8;'>PRO</span></h1>
            <p style='font-size: 1.1rem; opacity: 0.9; margin-top: 10px;'>Elevate your career with AI-powered skill alignment and actionable roadmaps.</p>
        </div>
    """, unsafe_allow_html=True)

def render_sidebar():
    with st.sidebar:
        st.image("https://cdn-icons-png.flaticon.com/512/1063/1063376.png", width=80)
        st.title("Navigation")
        page = st.radio("Go to", ["🏠 Home", "🔍 Analysis", "📊 Insights", "💡 Recommendations"])
        st.markdown("---")
        st.info("💡 **Tip:** Detailed Job Descriptions yield better gap analysis.")
        return page

def render_metrics(score, matched, missing):
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
            <div class="metric-card">
                <p style="color: #64748b; font-size: 0.9rem; margin-bottom: 4px;">Match Score</p>
                <h2 style="color: #1e3a8a; margin-bottom: 0;">{score}%</h2>
            </div>
        """, unsafe_allow_html=True)
        st.progress(score / 100)
    with col2:
        st.markdown(f"""
            <div class="metric-card">
                <p style="color: #64748b; font-size: 0.9rem; margin-bottom: 4px;">Skills Matched</p>
                <h2 style="color: #059669; margin-bottom: 0;">{matched}</h2>
            </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
            <div class="metric-card">
                <p style="color: #64748b; font-size: 0.9rem; margin-bottom: 4px;">Skills Missing</p>
                <h2 style="color: #dc2626; margin-bottom: 0;">{missing}</h2>
            </div>
        """, unsafe_allow_html=True)

# --- CORE APPLICATION LOGIC ---
def main():
    selected_page = render_sidebar()
    
    # Initialize session state for persistent data across tabs
    if 'results' not in st.session_state:
        st.session_state.results = None

    if selected_page == "🏠 Home":
        render_header()
        st.markdown("""
            ### How it works? (NLP Pipeline)
            1. **Text Extraction**: Uses `pdfplumber` to extract raw text from your resume.
            2. **Preprocessing**: Uses `spaCy` to clean, tokenize, and lemmatize the text.
            3. **Skill Extraction**: Uses rule-based Named Entity Recognition (NER) to pull technical and soft skills.
            4. **Similarity Matching**: Applies `TF-IDF` and `Cosine Similarity` to score your resume against the Job Description.
            5. **Gap Analysis**: Generates an actionable roadmap for missing skills based on frequency.
        """)

    elif selected_page == "🔍 Analysis":
        st.header("🔍 Start Analysis")
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📄 Upload Resume")
            uploaded_file = st.file_uploader("Choose a PDF or TXT resume", type=["pdf", "txt"])
                
        with col2:
            st.subheader("💼 Job Description")
            jd_input = st.text_area("Paste the job description here...", height=200)

        if st.button("🚀 Analyze Now", type="primary", use_container_width=True):
            if not uploaded_file or not jd_input.strip():
                st.warning("⚠️ Please provide both a resume file and a job description.")
                return

            with st.spinner("Executing NLP Pipeline..."):
                # STEP 1: Extraction
                resume_text = get_raw_text(uploaded_file)
                if not resume_text or not resume_text.strip():
                    st.error("❌ Could not extract text from the provided file. Please try another file.")
                    return

                # STEP 2: Preprocessing
                clean_res = preprocess_text(resume_text)
                clean_jd = preprocess_text(jd_input)
                
                # STEP 3: Skill Extraction
                res_tech, res_soft = extractor.get_categorized_skills(resume_text)
                jd_tech, jd_soft = extractor.get_categorized_skills(jd_input)
                
                # STEP 4: Similarity Matching & Gap Analysis
                res_all_skills = res_tech.union(res_soft)
                jd_all_skills = jd_tech.union(jd_soft)
                
                score = matcher.calculate_similarity(clean_res, clean_jd)
                analysis = matcher.analyze_gaps(res_all_skills, jd_all_skills)
                
                # STEP 5: Analytics & Roadmap
                importance = calculate_skill_importance(jd_input, jd_all_skills)
                roadmap = get_actionable_roadmap(analysis["missing_skills"], importance)
                
                # Save to session state
                st.session_state.results = {
                    "score": score,
                    "analysis": analysis,
                    "importance": importance,
                    "roadmap": roadmap,
                    "tech_skills": (res_tech, jd_tech),
                    "soft_skills": (res_soft, jd_soft)
                }
                st.success("✅ Analysis complete! Check Insights and Recommendations tabs.")

        # Show high-level results immediately if available
        if st.session_state.results:
            st.markdown("---")
            res = st.session_state.results
            render_metrics(res["score"], res["analysis"]["match_count"], res["analysis"]["missing_count"])

    elif selected_page == "📊 Insights":
        if not st.session_state.results:
            st.info("Please run an analysis first in the 'Analysis' section.")
            return
            
        st.header("📊 Profile Insights")
        res = st.session_state.results
        
        st.subheader("Skills Overview")
        tab1, tab2 = st.tabs(["Technical Skills", "Soft Skills"])
        
        with tab1:
            res_tech, jd_tech = res["tech_skills"]
            matched_tech = res_tech.intersection(jd_tech)
            missing_tech = jd_tech.difference(res_tech)
            
            st.markdown("##### ✅ Matched")
            if matched_tech:
                for s in matched_tech: st.markdown(f'<span class="skill-tag matched">{s}</span>', unsafe_allow_html=True)
            else: st.write("No matches.")
            
            st.markdown("##### ❌ Missing")
            if missing_tech:
                for s in missing_tech: st.markdown(f'<span class="skill-tag missing">{s}</span>', unsafe_allow_html=True)
            else: st.write("All matched!")

        with tab2:
            res_soft, jd_soft = res["soft_skills"]
            matched_soft = res_soft.intersection(jd_soft)
            missing_soft = jd_soft.difference(res_soft)
            
            st.markdown("##### ✅ Matched")
            if matched_soft:
                for s in matched_soft: st.markdown(f'<span class="skill-tag matched">{s}</span>', unsafe_allow_html=True)
            else: st.write("No matches.")
            
            st.markdown("##### ❌ Missing")
            if missing_soft:
                for s in missing_soft: st.markdown(f'<span class="skill-tag missing">{s}</span>', unsafe_allow_html=True)
            else: st.write("All matched!")

    elif selected_page == "💡 Recommendations":
        if not st.session_state.results:
            st.info("Please run an analysis first in the 'Analysis' section.")
            return
            
        st.header("💡 Personalized Recommendations")
        res = st.session_state.results
        
        st.subheader("🚀 Actionable Roadmap")
        roadmap = res["roadmap"]
        
        if not roadmap:
            st.success("🎉 You have matched almost all required skills! No major gaps found.")
        else:
            for category, skills in roadmap.items():
                st.markdown(f"""
                    <div class="roadmap-section">
                        <h4 style="margin: 0; color: #1e3a8a;">{category}</h4>
                        <p style="margin: 5px 0 0; color: #64748b;">{", ".join(skills)}</p>
                    </div>
                """, unsafe_allow_html=True)
            
        st.markdown("---")
        st.subheader("📥 Download Report")
        col1, col2 = st.columns(2)
        
        report_data = {
            "score": res["score"],
            "matched_skills": res["analysis"]["matched_skills"],
            "missing_skills": res["analysis"]["missing_skills"],
            "roadmap": roadmap
        }
        
        with col1:
            pdf_bytes = generate_pdf_report(report_data)
            st.download_button(
                label="📄 Download PDF Report",
                data=pdf_bytes,
                file_name="resume_analysis.pdf",
                mime="application/pdf",
                use_container_width=True
            )
            
        with col2:
            json_str = generate_json_summary(report_data)
            st.download_button(
                label="📊 Download JSON Summary",
                data=json_str,
                file_name="resume_analysis.json",
                mime="application/json",
                use_container_width=True
            )

if __name__ == "__main__":
    main()
