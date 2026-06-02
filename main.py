import os
import io
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate

from utils.pdf_parser import extract_text_from_pdf
from utils.scoring_engine import calculate_hybrid_score
from utils.schema import (
    JDExtractionSchema, 
    ResumeExtractionSchema,
    InterviewPrepSchema, 
    RoadmapSchema, 
    RecruiterVerdictSchema
)

load_dotenv()

app = FastAPI(title="Career Intelligence Platform API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- NEW HEALTH CHECK ENDPOINT ADDED HERE ---
@app.get("/")
def health_check():
    return {"status": "AI Copilot API is active and running"}
# --------------------------------------------

def initialize_ai_model(api_key):
    return ChatGroq(
        temperature=0.0, 
        model_name="llama-3.3-70b-versatile", 
        groq_api_key=api_key
    )

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise RuntimeError("GROQ_API_KEY missing.")

llm = initialize_ai_model(api_key)

parser_jd = PydanticOutputParser(pydantic_object=JDExtractionSchema)
parser_resume = PydanticOutputParser(pydantic_object=ResumeExtractionSchema)
parser_interview = PydanticOutputParser(pydantic_object=InterviewPrepSchema)
parser_roadmap = PydanticOutputParser(pydantic_object=RoadmapSchema)
parser_verdict = PydanticOutputParser(pydantic_object=RecruiterVerdictSchema)

@app.post("/api/analyze")
async def execute_intelligence_workflow(
    resume: UploadFile = File(...),
    job_description: str = Form(...)
):
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="Job description empty.")
        
    try:
        resume_bytes = await resume.read()
        resume_file_mock = io.BytesIO(resume_bytes)
        resume_text = extract_text_from_pdf(resume_file_mock)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF Parsing Failed: {str(e)}")

    try:
        # 1. EXHAUSTIVE CATEGORIZED JD EXTRACTION
        prompt_jd = PromptTemplate(
            template="""You are a meticulous Senior Technical Recruiter. Your task is EXHAUSTIVE extraction and categorization.
            Read the Job Description line-by-line and extract EVERY SINGLE technical skill, framework, language, and tool.
            Categorize them strictly into: Core Skills, Tools & Frameworks, and Preferred/Bonus Skills.
            
            CRITICAL RULES:
            1. DO NOT summarize. If the JD lists 25 skills, you MUST extract all 25.
            2. Extract full compound names (e.g., 'Object Oriented Programming'). Do not split them.
            
            Job Description: {jd}
            
            {fi}""",
            input_variables=["jd"],
            partial_variables={"fi": parser_jd.get_format_instructions()}
        )
        raw_jd = llm.invoke(prompt_jd.format(jd=job_description))
        jd_data = parser_jd.parse(raw_jd.content)

        # 2. EXHAUSTIVE RESUME EXTRACTION
        prompt_resume = PromptTemplate(
            template="""You are a meticulous Senior Technical Recruiter. Your task is EXHAUSTIVE extraction.
            Read this raw, messy resume text line-by-line and extract EVERY SINGLE technical skill and tool the candidate possesses.
            
            CRITICAL RULES:
            1. DO NOT summarize. Extract absolutely every technical keyword found in the text.
            2. DO NOT split multi-word skills (e.g., 'Machine Learning' must remain 'Machine Learning').
            3. Ignore line breaks and messy spacing.
            4. Evaluate the required booleans accurately.
            
            Resume Text: {rt}
            
            {fi}""",
            input_variables=["rt"],
            partial_variables={"fi": parser_resume.get_format_instructions()}
        )
        raw_resume = llm.invoke(prompt_resume.format(rt=resume_text))
        resume_data = parser_resume.parse(raw_resume.content)

        # 3. LLM Generates Qualitative Verdict
        prompt_verdict = PromptTemplate(
            template="Evaluate resume: {rt} against JD: {jd}. Identify structural red flags.\n{fi}",
            input_variables=["rt", "jd"],
            partial_variables={"fi": parser_verdict.get_format_instructions()}
        )
        raw_verdict = llm.invoke(prompt_verdict.format(rt=resume_text, jd=job_description))
        verdict_dict = parser_verdict.parse(raw_verdict.content)

        # 4. PYTHON WEIGHTED SCORING ENGINE
        analysis_dict, stable_match_score = calculate_hybrid_score(jd_data, resume_data, verdict_dict)
        analysis_dict["match_percentage"] = stable_match_score

        # 5. LLM Generates Roadmap & Prep
        interview_data = {"technical_questions": [], "preparation_tips": []}
        roadmap_data = {"overview": "No core skill gaps detected.", "weekly_roadmap": []}
        missing_combined = analysis_dict["missing_skills"]

        if missing_combined:
            prompt_interview = PromptTemplate(
                template="JD: {jd}. Missing: {ms}. Generate interview prep.\n{fi}",
                input_variables=["jd", "ms"],
                partial_variables={"fi": parser_interview.get_format_instructions()}
            )
            raw_interview = llm.invoke(prompt_interview.format(jd=job_description, ms=", ".join(missing_combined)))
            interview_data = parser_interview.parse(raw_interview.content).dict()

            prompt_roadmap = PromptTemplate(
                template="Create 4-week roadmap for missing skills: {ms}.\n{fi}",
                input_variables=["ms"],
                partial_variables={"fi": parser_roadmap.get_format_instructions()}
            )
            raw_roadmap = llm.invoke(prompt_roadmap.format(ms=", ".join(missing_combined)))
            roadmap_data = parser_roadmap.parse(raw_roadmap.content).dict()

        return {
            "status": "success",
            "match_score": stable_match_score,
            "analysis": analysis_dict,
            "verdict": verdict_dict.dict(),
            "interview_prep": interview_data,
            "roadmap": roadmap_data
        }
        
    except Exception as e:
        error_msg = str(e)
        print(f"\n[CRITICAL BACKEND ERROR]: {error_msg}\n")
        if "Rate limit reached" in error_msg or "429" in error_msg:
            raise HTTPException(status_code=429, detail="AI provider limit reached. Please wait 2 minutes and try again.")
        else:
            raise HTTPException(status_code=500, detail=f"AI processing failed: {error_msg}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)