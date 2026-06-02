import os
import time
import streamlit as st
import plotly.graph_objects as go
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from utils.pdf_parser import extract_text_from_pdf
from utils.schema import ResumeAnalysisSchema, InterviewPrepSchema, BulletEnhancerSchema, RoadmapSchema, RecruiterVerdictSchema
from fpdf import FPDF

# Load environment variables
load_dotenv()

def initialize_ai_model(api_key):
    return ChatGroq(
        temperature=0.2,
        model_name="llama-3.3-70b-versatile",
        groq_api_key=api_key
    )

def generate_pdf_report(verdict_data, analysis_data, interview_data, roadmap_data):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    def add_text(text, is_bold=False, size=12):
        clean_text = str(text).replace('\u2019', "'").replace('\u2018', "'").replace('\u2013', "-").replace('\u2014', "-")
        style = 'B' if is_bold else ''
        pdf.set_font("helvetica", style=style, size=size)
        pdf.multi_cell(0, 7, clean_text)
        pdf.ln(2)

    add_text("AI INTERNSHIP COPILOT - FINAL REPORT", is_bold=True, size=16)
    pdf.ln(5)

    if verdict_data:
        add_text("1. FROM THE RECRUITER'S DESK", is_bold=True, size=14)
        add_text(f"Final Decision: {verdict_data.final_verdict}", is_bold=True)
        add_text(f"Impression: {verdict_data.overall_impression}")
        pdf.ln(3)
        
        add_text("Hiring Risks:", is_bold=True)
        for risk in verdict_data.hiring_risks:
            add_text(f"- {risk}")
        pdf.ln(3)
        
        add_text("Critical Resume Red Flags:", is_bold=True)
        if not verdict_data.red_flags:
            add_text("No major red flags detected.")
        else:
            for flag in verdict_data.red_flags:
                add_text(f"[ISSUE]: {flag.issue}", is_bold=True)
                add_text(f"[WHY IT MATTERS]: {flag.why_it_matters}")
                add_text(f"[SUGGESTED FIX]: {flag.suggested_fix}")
                pdf.ln(2)
        pdf.ln(5)

    if analysis_data:
        add_text("2. TECHNICAL SKILL GAP ANALYSIS", is_bold=True, size=14)
        add_text(f"JD Match Percentage: {analysis_data.match_percentage}%", is_bold=True)
        pdf.ln(2)
        
        add_text("Core Strengths:", is_bold=True)
        for strength in analysis_data.strengths:
            add_text(f"- {strength}")
        pdf.ln(2)
        
        add_text("Missing Key Skills:", is_bold=True)
        if analysis_data.missing_skills:
            for skill in analysis_data.missing_skills:
                add_text(f"- {skill}")
        else:
            add_text("No major technical skills missing.")
        pdf.ln(5)

    if interview_data:
        add_text("3. TARGETED INTERVIEW PREPARATION", is_bold=True, size=14)
        add_text("Technical Questions to Expect:", is_bold=True)
        for question in interview_data.technical_questions:
            add_text(f"- {question}")
        pdf.ln(2)
        
        add_text("Preparation Tips:", is_bold=True)
        for tip in interview_data.preparation_tips:
            add_text(f"- {tip}")
        pdf.ln(5)

    if roadmap_data:
        add_text("4. 30-DAY PERSONALIZED LEARNING ROADMAP", is_bold=True, size=14)
        add_text(f"{roadmap_data.overview}")
        pdf.ln(2)
        for week in roadmap_data.weekly_roadmap:
            add_text(f"[{week.week_number}]: {week.focus_area}", is_bold=True)
            for item in week.action_items:
                add_text(f"- {item}")
            pdf.ln(2)

    return bytes(pdf.output())

def create_gauge_chart(score):
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "JD Match Score", 'font': {'size': 18, 'color': '#0F172A'}},
        gauge = {
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "#E2E8F0"},
            'bar': {'color': "#0EA5E9"},
            'bgcolor': "#F1F5F9",
            'steps': [
                {'range': [0, 50], 'color': "rgba(239, 68, 68, 0.1)"},
                {'range': [50, 75], 'color': "rgba(245, 158, 11, 0.1)"},
                {'range': [75, 100], 'color': "rgba(16, 185, 129, 0.1)"}
            ],
        }
    ))
    fig.update_layout(height=280, margin=dict(l=10, r=10, t=40, b=10), paper_bgcolor="rgba(0,0,0,0)", font={'color': "#0F172A"})
    return fig

def render_skill_pills(skills, color_hex, bg_hex):
    html = ""
    for skill in skills:
        html += f"""
        <span style="
            background-color: {bg_hex}; 
            color: {color_hex}; 
            padding: 6px 16px; 
            border-radius: 20px; 
            margin: 5px 5px 5px 0; 
            display: inline-block; 
            font-size: 13px; 
            font-weight: 600;
            border: 1px solid {color_hex}30;
        ">
            {skill}
        </span>
        """
    st.markdown(html, unsafe_allow_html=True)

def main():
    st.set_page_config(page_title="AI Internship Copilot", layout="wide", initial_sidebar_state="collapsed")
    
    # --- ULTRA-PREMIUM SAAS CSS INJECTION ---
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif !important;
        }

        /* True SaaS Background (Off-white for contrast) */
        .stApp {
            background-color: #F8FAFC !important; 
        }
        
        /* Hide Streamlit Header Anchor Links */
        h1 a svg, h2 a svg, h3 a svg { display: none !important; }
        h1 a, h2 a, h3 a { pointer-events: none; }
        
        /* True White Cards with Softer, Deeper Shadows */
        div[data-testid="stVerticalBlock"] > div[style*="border"] {
            background-color: #FFFFFF !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 20px !important;
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05), 0 4px 6px -2px rgba(0, 0, 0, 0.025) !important;
            padding: 28px !important;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        }
        
        div[data-testid="stVerticalBlock"] > div[style*="border"]:hover {
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04) !important;
            transform: translateY(-4px) !important;
            border-color: #CBD5E1 !important;
        }

        /* Refined Inputs */
        .stTextInput>div>div>input, .stTextArea>div>div>textarea {
            border-radius: 12px;
            border: 1px solid #E2E8F0;
            background-color: #F8FAFC;
            color: #0F172A;
            padding: 14px;
            font-size: 15px;
            transition: all 0.2s ease;
        }
        
        .stTextInput>div>div>input:focus, .stTextArea>div>div>textarea:focus {
            border-color: #4F46E5; 
            box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.15);
            background-color: #FFFFFF;
        }

        /* The Premium Hero Button */
        .stButton>button {
            border-radius: 50px !important;
            border: none !important;
            background: linear-gradient(135deg, #4F46E5 0%, #0EA5E9 100%) !important; 
            color: #FFFFFF !important;
            font-weight: 600 !important;
            font-size: 16px !important;
            letter-spacing: 0.5px !important;
            padding: 14px 32px !important;
            box-shadow: 0 10px 25px -5px rgba(79, 70, 229, 0.4) !important;
            transition: all 0.3s ease !important;
        }
        
        .stButton>button:hover {
            box-shadow: 0 15px 35px -5px rgba(79, 70, 229, 0.6) !important;
            transform: translateY(-2px) !important;
            color: #FFFFFF !important;
        }
        
        .stButton>button:active {
            transform: translateY(1px) !important;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 32px;
            border-bottom: 2px solid #F1F5F9;
        }
        .stTabs [data-baseweb="tab"] {
            height: 55px;
            white-space: pre-wrap;
            background-color: transparent;
            border-radius: 0px;
            gap: 1px;
            padding-top: 10px;
            padding-bottom: 10px;
            color: #64748B;
            font-weight: 600;
            font-size: 15px;
            border-bottom: 3px solid transparent;
        }
        .stTabs [aria-selected="true"] {
            color: #4F46E5 !important;
            border-bottom-color: #4F46E5 !important;
        }

        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        </style>
    """, unsafe_allow_html=True)

    # --- ENHANCED HERO SECTION ---
    st.markdown("""
        <div style='text-align: center; padding: 40px 0 40px 0;'>
            <div style="display: flex; justify-content: center; margin-bottom: 20px;">
                <span style="background-color: #EFF6FF; color: #2563EB; padding: 6px 16px; border-radius: 20px; font-size: 13px; font-weight: 600; border: 1px solid #BFDBFE;">
                    Powered by Llama-3.3 & LangChain
                </span>
            </div>
            <h1 style='color: #0F172A; font-size: 3.8rem; font-weight: 800; margin-bottom: 15px; line-height: 1.1;'>
                Land more tech interviews with <br>
                <span style='background: -webkit-linear-gradient(45deg, #4F46E5, #0EA5E9); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>AI Internship Copilot</span>
            </h1>
            <p style='color: #64748B; font-size: 1.2rem; font-weight: 400; max-width: 600px; margin: 0 auto;'>
                ATS Check, Skill Gap Analysis, and Technical Interview Prep designed specifically for engineering roles.
            </p>
        </div>
    """, unsafe_allow_html=True)

    if "analysis_data" not in st.session_state:
        st.session_state.analysis_data = None
    if "interview_data" not in st.session_state:
        st.session_state.interview_data = None
    if "roadmap_data" not in st.session_state:
        st.session_state.roadmap_data = None
    if "verdict_data" not in st.session_state:
        st.session_state.verdict_data = None

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        st.error("Error: Groq API Key is missing. Please check your .env file.")
        return

    try:
        llm = initialize_ai_model(api_key)
        search_tool = DuckDuckGoSearchRun()
        
        parser_analysis = PydanticOutputParser(pydantic_object=ResumeAnalysisSchema)
        parser_interview = PydanticOutputParser(pydantic_object=InterviewPrepSchema)
        parser_enhancer = PydanticOutputParser(pydantic_object=BulletEnhancerSchema)
        parser_roadmap = PydanticOutputParser(pydantic_object=RoadmapSchema)
        parser_verdict = PydanticOutputParser(pydantic_object=RecruiterVerdictSchema)
    except Exception as e:
        st.error(f"System Initialization Error: {str(e)}")
        return

    # --- TWO-COLUMN INPUT DASHBOARD ---
    col_input1, col_input2 = st.columns(2, gap="large")
    
    resume_text = ""
    with col_input1:
        with st.container(border=True):
            st.markdown("<h3 style='color: #0F172A; font-size: 1.5rem; margin-bottom: 5px;'>Document Ingestion</h3>", unsafe_allow_html=True)
            st.markdown("<p style='color: #64748B; font-size: 0.95rem; margin-bottom: 15px;'>Upload your latest engineering resume (PDF only).</p>", unsafe_allow_html=True)
            uploaded_resume = st.file_uploader("", type=["pdf"], label_visibility="collapsed")
            
            if uploaded_resume:
                st.success("Resume Parsed Successfully.")
                resume_text = extract_text_from_pdf(uploaded_resume)
                if "Error extracting PDF" in resume_text:
                    st.error(resume_text)
                    return

    with col_input2:
        with st.container(border=True):
            st.markdown("<h3 style='color: #0F172A; font-size: 1.5rem; margin-bottom: 5px;'>Target Role Definition</h3>", unsafe_allow_html=True)
            st.markdown("<p style='color: #64748B; font-size: 0.95rem; margin-bottom: 15px;'>Paste the exact Job Description you are applying for.</p>", unsafe_allow_html=True)
            job_description = st.text_area("", height=135, placeholder="Paste JD here...", label_visibility="collapsed")

    st.write("") 

    # --- CENTERED CTA BUTTON ---
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1.5, 1])
    with col_btn2:
        analyze_pressed = st.button("Analyze Fit & Generate Copilot Plan", use_container_width=True)

    if analyze_pressed:
        if not job_description.strip() or not uploaded_resume:
            st.warning("Please upload a resume and enter a Job Description before analyzing.")
            return

        with st.spinner("Fetching live industry trends..."):
            search_query = f"Top required skills and current industry trends for {job_description[:50]} role"
            try:
                live_web_data = search_tool.invoke(search_query)
            except Exception as e:
                live_web_data = f"Search tool error: {str(e)}"
                
        with st.spinner("Analyzing resume against job requirements..."):
            prompt_analysis = PromptTemplate(
                template="""You are an Expert Technical Recruiter. Review the provided Resume Text against the Target Job Description AND the Live Industry Data.
                Resume Text: {resume_text}
                Target Job Description: {job_description}
                Live Industry Data: {live_web_data}
                {format_instructions}""",
                input_variables=["resume_text", "job_description", "live_web_data"],
                partial_variables={"format_instructions": parser_analysis.get_format_instructions()}
            )
            try:
                raw_analysis_response = llm.invoke(prompt_analysis.format(resume_text=resume_text, job_description=job_description, live_web_data=live_web_data))
                st.session_state.analysis_data = parser_analysis.parse(raw_analysis_response.content)
            except Exception as e:
                st.error(f"Analysis Parsing Error: {str(e)}")
                return 
        
        time.sleep(2)

        with st.spinner("Simulating Recruiter Evaluation..."):
            prompt_verdict = PromptTemplate(
                template="""You are a strict Senior Technical Recruiter evaluating a candidate's resume for the following job description: {job_description}.
                Here is the resume text: {resume_text}
                Be ruthlessly honest. Look for formatting red flags, weak impact statements, missing links, missing metrics, or exaggerated claims.
                {format_instructions}""",
                input_variables=["resume_text", "job_description"],
                partial_variables={"format_instructions": parser_verdict.get_format_instructions()}
            )
            try:
                raw_verdict_response = llm.invoke(prompt_verdict.format(resume_text=resume_text, job_description=job_description))
                st.session_state.verdict_data = parser_verdict.parse(raw_verdict_response.content)
            except Exception as e:
                st.error(f"Verdict Parsing Error: {str(e)}")

        time.sleep(2)

        if st.session_state.analysis_data.missing_skills:
            with st.spinner("Generating targeted interview questions..."):
                prompt_interview = PromptTemplate(
                    template="""You are a strict Technical Interviewer. Job description: {job_description}. Candidate's missing skills: {missing_skills}.
                    Generate highly specific, technical interview questions to test these missing areas. Provide practical study tips.
                    {format_instructions}""",
                    input_variables=["job_description", "missing_skills"],
                    partial_variables={"format_instructions": parser_interview.get_format_instructions()}
                )
                try:
                    raw_interview_response = llm.invoke(prompt_interview.format(job_description=job_description, missing_skills=", ".join(st.session_state.analysis_data.missing_skills)))
                    st.session_state.interview_data = parser_interview.parse(raw_interview_response.content)
                except Exception as e:
                    st.error(f"Interview Prep Parsing Error: {str(e)}")

            time.sleep(2)

            with st.spinner("Architecting learning roadmap..."):
                prompt_roadmap = PromptTemplate(
                    template="""You are an Expert Career Mentor. The candidate is missing these skills: {missing_skills}.
                    Create a highly actionable 4-week learning roadmap for them to master these specific skills. 
                    {format_instructions}""",
                    input_variables=["missing_skills"],
                    partial_variables={"format_instructions": parser_roadmap.get_format_instructions()}
                )
                try:
                    raw_roadmap_response = llm.invoke(prompt_roadmap.format(missing_skills=", ".join(st.session_state.analysis_data.missing_skills)))
                    st.session_state.roadmap_data = parser_roadmap.parse(raw_roadmap_response.content)
                except Exception as e:
                    st.error(f"Roadmap Parsing Error: {str(e)}")

    # ==========================================
    # UI RENDERING BLOCK (OUTPUT DASHBOARD)
    # ==========================================
    if st.session_state.analysis_data:
        st.write("") 
        st.success("Workflow Execution Complete.")
        st.divider()
        
        # DETERMINISTIC SCORING LOGIC
        def calculate_strict_score(analysis_data):
            total_strengths = len(analysis_data.strengths) if analysis_data.strengths else 0
            total_missing = len(analysis_data.missing_skills) if analysis_data.missing_skills else 0
            total_skills = total_strengths + total_missing
            
            if total_skills == 0:
                return 0
                
            score = (total_strengths / total_skills) * 100
            return round(score)

        stable_match_score = calculate_strict_score(st.session_state.analysis_data)
        
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "Executive Dashboard", 
            "Skill Gap Analysis", 
            "Interview Copilot", 
            "30-Day Roadmap", 
            "Export Report"
        ])

        with tab1:
            col_score, col_verdict = st.columns([1, 1])
            with col_score:
                with st.container(border=True):
                    st.plotly_chart(create_gauge_chart(stable_match_score), use_container_width=True)
                    
            with col_verdict:
                with st.container(border=True):
                    st.markdown("<h3 style='color: #0F172A; font-size: 1.3rem;'>Recruiter Verdict</h3>", unsafe_allow_html=True)
                    if st.session_state.verdict_data:
                        verdict = st.session_state.verdict_data.final_verdict
                        if "STRONG HIRE" in verdict.upper():
                            st.success(f"Decision: {verdict}")
                        elif "REJECT" in verdict.upper():
                            st.error(f"Decision: {verdict}")
                        else:
                            st.warning(f"Decision: {verdict}")
                        st.markdown(f"<p style='color: #475569; line-height: 1.6;'>{st.session_state.verdict_data.overall_impression}</p>", unsafe_allow_html=True)

            st.write("")
            col_strengths, col_risks = st.columns(2)
            with col_strengths:
                with st.container(border=True):
                    st.markdown("<h3 style='color: #0F172A; font-size: 1.3rem;'>Core Strengths</h3>", unsafe_allow_html=True)
                    for strength in st.session_state.analysis_data.strengths:
                        st.markdown(f"<li style='color: #475569; margin-bottom: 8px;'>{strength}</li>", unsafe_allow_html=True)
                    
            with col_risks:
                with st.container(border=True):
                    st.markdown("<h3 style='color: #0F172A; font-size: 1.3rem;'>Hiring Risks</h3>", unsafe_allow_html=True)
                    if st.session_state.verdict_data:
                        for risk in st.session_state.verdict_data.hiring_risks:
                            st.markdown(f"<li style='color: #475569; margin-bottom: 8px;'>{risk}</li>", unsafe_allow_html=True)

            if st.session_state.verdict_data and st.session_state.verdict_data.red_flags:
                st.write("")
                with st.container(border=True):
                    st.markdown("<h3 style='color: #0F172A; font-size: 1.3rem;'>Critical Resume Red Flags</h3>", unsafe_allow_html=True)
                    for flag in st.session_state.verdict_data.red_flags:
                        st.error(f"Issue: {flag.issue}\n\nFix: {flag.suggested_fix}")

        with tab2:
            st.markdown("<h2 style='color: #0F172A;'>Technical Skill Gap Analysis</h2>", unsafe_allow_html=True)
            with st.container(border=True):
                st.markdown("<h3 style='color: #0F172A; font-size: 1.3rem;'>Missing Key Skills</h3>", unsafe_allow_html=True)
                if st.session_state.analysis_data.missing_skills:
                    render_skill_pills(st.session_state.analysis_data.missing_skills, "#DC2626", "rgba(239, 68, 68, 0.1)")
                else:
                    st.success("No major technical skills missing.")

        with tab3:
            if st.session_state.interview_data:
                st.markdown("<h2 style='color: #0F172A;'>Targeted Interview Preparation</h2>", unsafe_allow_html=True)
                with st.container(border=True):
                    st.markdown("<h3 style='color: #0F172A; font-size: 1.3rem;'>Technical Questions to Expect</h3>", unsafe_allow_html=True)
                    for q in st.session_state.interview_data.technical_questions:
                        st.markdown(f"<li style='color: #475569; margin-bottom: 8px;'>{q}</li>", unsafe_allow_html=True)
                
                with st.container(border=True):
                    st.markdown("<h3 style='color: #0F172A; font-size: 1.3rem;'>Preparation Tips</h3>", unsafe_allow_html=True)
                    for tip in st.session_state.interview_data.preparation_tips:
                        st.info(f"Tip: {tip}")

        with tab4:
            if st.session_state.roadmap_data:
                st.markdown("<h2 style='color: #0F172A;'>30-Day Personalized Learning Roadmap</h2>", unsafe_allow_html=True)
                for week in st.session_state.roadmap_data.weekly_roadmap:
                    with st.expander(f"{week.week_number}: {week.focus_area}", expanded=True):
                        for item in week.action_items:
                            st.write(f"- {item}")

        with tab5:
            st.markdown("<h2 style='color: #0F172A;'>Export Your Data</h2>", unsafe_allow_html=True)
            with st.container(border=True):
                st.markdown("<p style='color: #475569;'>Generate a detailed PDF report of your analysis.</p>", unsafe_allow_html=True)
                pdf_bytes = generate_pdf_report(
                    st.session_state.verdict_data,
                    st.session_state.analysis_data,
                    st.session_state.interview_data,
                    st.session_state.roadmap_data
                )
                st.download_button(
                    label="Download Full Report (PDF)",
                    data=pdf_bytes,
                    file_name="AI_Copilot_Report.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

    # --- STEP 3 ENHANCER UI ---
    st.divider()
    with st.container(border=True):
        st.markdown("<h3 style='color: #0F172A; font-size: 1.5rem;'>AI Resume Bullet Enhancer (STAR Method)</h3>", unsafe_allow_html=True)
        weak_bullet = st.text_area("", placeholder="e.g., Made a website using React and Node.js", label_visibility="collapsed")
        
        if st.button("Enhance to STAR Format", use_container_width=True):
            if not weak_bullet.strip():
                st.warning("Please enter a bullet point first.")
            else:
                with st.spinner("Engineering your bullet point..."):
                    prompt_enhancer = PromptTemplate(
                        template="""You are an Expert Resume Writer. Rewrite the following weak bullet point using the strict STAR method: {weak_bullet}. 
                        If exact metrics aren't provided, use placeholders like '[X]%'.
                        {format_instructions}""",
                        input_variables=["weak_bullet"],
                        partial_variables={"format_instructions": parser_enhancer.get_format_instructions()}
                    )
                    try:
                        raw_response = llm.invoke(prompt_enhancer.format(weak_bullet=weak_bullet))
                        enhanced_data = parser_enhancer.parse(raw_response.content)
                        st.success("Bullet Point Enhanced.")
                        with st.container(border=True):
                            st.write("Original:", enhanced_data.original_bullet)
                            st.write("STAR Format:", enhanced_data.star_bullet)
                            st.info(f"Why this is better: {enhanced_data.improvement_explanation}")
                    except Exception as e:
                        st.error(f"Enhancement Error: {str(e)}")

if __name__ == "__main__":
    main()