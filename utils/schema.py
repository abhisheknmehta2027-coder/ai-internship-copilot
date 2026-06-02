from pydantic import BaseModel, Field
from typing import List

class RedFlag(BaseModel):
    issue: str = Field(description="Description of the formatting or structural issue")
    why_it_matters: str = Field(description="Why recruiters dislike this")
    suggested_fix: str = Field(description="How to fix it")

# ==========================================
# 1. JD EXTRACTION SCHEMA (UPDATED FOR WEIGHTED CATEGORIES)
# ==========================================
class JDExtractionSchema(BaseModel):
    core_skills: List[str] = Field(
        description="EXHAUSTIVE list of strictly REQUIRED core technical skills (e.g., Python, Machine Learning). DO NOT summarize."
    )
    tools_and_frameworks: List[str] = Field(
        description="EXHAUSTIVE list of software tools/frameworks (e.g., Docker, React, AWS) explicitly required. DO NOT summarize."
    )
    preferred_skills: List[str] = Field(
        description="EXHAUSTIVE list of PREFERRED, 'Good to have', or bonus skills. DO NOT summarize."
    )

# ==========================================
# 2. RESUME EXTRACTION SCHEMA 
# ==========================================
class ResumeExtractionSchema(BaseModel):
    extracted_skills: List[str] = Field(
        description="EXHAUSTIVE list of ALL technical skills clearly found in the candidate's resume. Extract every single one. DO NOT summarize."
    )
    extracted_tools: List[str] = Field(
        description="EXHAUSTIVE list of ALL software tools/frameworks/languages clearly found in the candidate's resume. Extract every single one."
    )
    experience_met: bool = Field(description="True if required years of experience met.")
    education_met: bool = Field(description="True if education requirements met.")
    metrics_used: bool = Field(description="True if resume extensively uses numbers/metrics.")
    relevant_projects: bool = Field(description="True if candidate has projects relevant to the JD.")

# ==========================================
# EXISTING SCHEMAS
# ==========================================
class RecruiterVerdictSchema(BaseModel):
    final_verdict: str = Field(description="Decision: STRONG HIRE, POTENTIAL INTERVIEW, or REJECT")
    overall_impression: str = Field(description="2-3 lines summarizing the recruiter's thoughts")
    hiring_risks: List[str] = Field(description="List of potential risks in hiring this candidate")
    red_flags: List[RedFlag] = Field(description="List of critical structural errors")

class InterviewPrepSchema(BaseModel):
    technical_questions: List[str] = Field(description="List of 5 tough interview questions based on missing skills")
    preparation_tips: List[str] = Field(description="Actionable tips for interview preparation")

class WeeklyPlan(BaseModel):
    week_number: str = Field(description="e.g., Week 1")
    focus_area: str = Field(description="e.g., Master React Hooks")
    action_items: List[str] = Field(description="Specific tasks to do")

class RoadmapSchema(BaseModel):
    overview: str = Field(description="Summary of the 30-day goal")
    weekly_roadmap: List[WeeklyPlan] = Field(description="Week by week breakdown")

class BulletEnhancerSchema(BaseModel):
    original_bullet: str = Field(...)
    star_bullet: str = Field(...)
    improvement_explanation: str = Field(...)