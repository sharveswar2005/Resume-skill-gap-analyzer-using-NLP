import streamlit as st
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.processor import get_raw_text, preprocess_text
from src.extractor import SkillExtractor
from src.analyzer import Analyzer
from utils.analytics import calculate_skill_importance, categorize_skill_level, get_actionable_roadmap
from utils.report_gen import generate_pdf_report, generate_json_summary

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
    
    /* Card Styling */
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
    .highlight { background-color: #eff6ff; color: #2563eb; border: 1px solid #3b82f633; }
    
    /* Hero Section */
    .hero-container {
        padding: 40px 0;
        text-align: center;
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
        color: white;
        border-radius: 24px;
        margin-bottom: 30px;
    }
    
    /* Roadmap Styling */
    .roadmap-section {
        background: white;
        padding: 20px;
        border-left: 4px solid #3b82f6;
        border-radius: 8px;
        margin-bottom: 15px;
    }
    </style>
""", unsafe_allow_html=True)

# --- RESOURCE LOADING ---
@st.cache_resource
def load_resources():
    skills_path = os.path.join("data", "skills.json")
    extractor = SkillExtractor(skills_path)
    analyzer = Analyzer()
    return extractor, analyzer

extractor, analyzer = load_resources()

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
        st.info("💡 **Tip:** High-quality Job Descriptions yield better gap analysis.")
        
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

def render_skill_charts(analysis_data, importance_dict):
    col1, col2 = st.columns(2)
    
    with col1:
        # Pie Chart: Match Distribution
        fig_pie = px.pie(
            names=["Matched", "Missing"],
            values=[len(analysis_data["matched_skills"]), len(analysis_data["missing_skills"])],
            color_discrete_sequence=["#10b981", "#ef4444"],
            hole=0.4,
            title="Skill Match Overview"
        )
        st.plotly_chart(fig_pie, use_container_width=True)
        
    with col2:
        # Bar Chart: Skill Importance (Top 10)
        top_skills = sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)[:10]
        if top_skills:
            df_skills = pd.DataFrame(top_skills, columns=["Skill", "Frequency"])
            fig_bar = px.bar(
                df_skills, x="Frequency", y="Skill",
                orientation='h',
                title="Top Skills in Job Description",
                color="Frequency",
                color_continuous_scale="Blues"
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("No frequency data available for a chart.")

# --- PAGE FUNCTIONS ---
def show_home():
    render_header()
    st.markdown("""
        ### How it works?
        1. **Upload** your resume (PDF or TXT).
        2. **Paste** the target Job Description.
        3. **Analyze** your profile to find skill gaps.
        4. **Discover** a roadmap to bridge those gaps.
    """)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.subheader("🎯 Focus")
        st.write("Identifies high-impact technical and soft skills.")
    with col2:
        st.subheader("📊 Visualize")
        st.write("Understand your fit through interactive charts.")
    with col3:
        st.subheader("🚀 Roadmap")
        st.write("Actionable steps to land your dream job.")

def main():
    selected_page = render_sidebar()
    
    # Session state for persistence
    if 'results' not in st.session_state:
        st.session_state.results = None

    if selected_page == "🏠 Home":
        show_home()
        
    elif selected_page == "🔍 Analysis":
        st.header("🔍 Start Analysis")
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📄 Upload Resume")
            uploaded_file = st.file_uploader("Choose a PDF or TXT resume", type=["pdf", "txt"])
            resume_text = get_raw_text(uploaded_file) if uploaded_file else None
                
        with col2:
            st.subheader("💼 Job Description")
            jd_input = st.text_area("Paste the job description here...", height=200)

        if st.button("🚀 Analyze Now", type="primary", use_container_width=True):
            if resume_text and jd_input:
                with st.spinner("Analyzing your profile..."):
                    # core NLP
                    clean_res = preprocess_text(resume_text)
                    clean_jd = preprocess_text(jd_input)
                    
                    res_tech, res_soft = extractor.get_categorized_skills(resume_text)
                    jd_tech, jd_soft = extractor.get_categorized_skills(jd_input)
                    
                    # analysis
                    score = analyzer.calculate_similarity(clean_res, clean_jd)
                    analysis = analyzer.analyze_gaps(res_tech.union(res_soft), jd_tech.union(jd_soft))
                    
                    # enhanced analytics
                    importance = calculate_skill_importance(jd_input, jd_tech.union(jd_soft))
                    roadmap = get_actionable_roadmap(analysis["missing_skills"], importance)
                    
                    # store in state
                    st.session_state.results = {
                        "score": score,
                        "analysis": analysis,
                        "importance": importance,
                        "roadmap": roadmap,
                        "tech_skills": (res_tech, jd_tech),
                        "soft_skills": (res_soft, jd_soft),
                        "raw_resume": resume_text,
                        "raw_clean_resume": clean_res
                    }
                    st.success("Analysis complete! Head over to Insights or Recommendations.")
            else:
                st.warning("Please provide both a resume and a job description.")

        if st.session_state.results:
            st.markdown("---")
            render_metrics(
                st.session_state.results["score"],
                len(st.session_state.results["analysis"]["matched_skills"]),
                len(st.session_state.results["analysis"]["missing_skills"])
            )
            
            with st.expander("📄 View Extracted Raw Skills"):
                c1, c2 = st.columns(2)
                c1.write("**Resume Technical Skills:**")
                c1.write(", ".join(st.session_state.results["tech_skills"][0]) or "None")
                c2.write("**Job Technical Skills:**")
                c2.write(", ".join(st.session_state.results["tech_skills"][1]) or "None")

    elif selected_page == "📊 Insights":
        if not st.session_state.results:
            st.info("Please run an analysis first in the 'Analysis' section.")
            return
            
        st.header("📊 Profile Insights")
        render_skill_charts(st.session_state.results["analysis"], st.session_state.results["importance"])
        
        st.subheader("Skills Overview")
        tab1, tab2 = st.tabs(["Technical Skills", "Soft Skills"])
        
        with tab1:
            res_tech, jd_tech = st.session_state.results["tech_skills"]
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
            res_soft, jd_soft = st.session_state.results["soft_skills"]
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
        
        # Roadmap
        st.subheader("🚀 Actionable Roadmap")
        roadmap = st.session_state.results["roadmap"]
        for category, skills in roadmap.items():
            st.markdown(f"""
                <div class="roadmap-section">
                    <h4 style="margin: 0; color: #1e3a8a;">{category}</h4>
                    <p style="margin: 5px 0 0; color: #64748b;">{", ".join(skills)}</p>
                </div>
            """, unsafe_allow_html=True)
            
        # Feedback
        st.markdown("---")
        st.subheader("📑 Resume Improvement Tips")
        missing_count = len(st.session_state.results["analysis"]["missing_skills"])
        if missing_count > 5:
            st.warning("⚠️ **Warning:** Your profile has significant gaps for this role. Consider focused upskilling.")
        
        st.markdown("""
            * **Keyword Optimization:** Ensure the 'Missing Skills' mentioned above are integrated into your resume if you have experience with them.
            * **Project Portfolio:** For high-priority missing technical skills, add a mini-project to your github/portfolio.
            * **Action Verbs:** Use strong action verbs like 'Developed', 'Optimized', or 'Managed' alongside your matched skills.
        """)
        
        # Downloads
        st.markdown("---")
        st.subheader("📥 Download Report")
        col1, col2 = st.columns(2)
        
        # Prep data for report
        report_data = {
            "score": st.session_state.results["score"],
            "matched_skills": st.session_state.results["analysis"]["matched_skills"],
            "missing_skills": st.session_state.results["analysis"]["missing_skills"],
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
