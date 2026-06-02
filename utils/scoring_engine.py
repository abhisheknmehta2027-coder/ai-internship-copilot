import re

# ==========================================
# ENTERPRISE SYNONYM KNOWLEDGE GRAPH
# ==========================================
SYNONYM_MAP = {
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "dl": "deep learning",
    "neural networks": "deep learning",
    "js": "javascript",
    "reactjs": "react",
    "react.js": "react",
    "nodejs": "node.js",
    "node": "node.js",
    "oop": "object oriented programming",
    "dsa": "data structures and algorithms",
    "rest": "rest api",
    "restful": "rest api",
    "github": "git", 
    "scikit learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "numpy": "numpy",
    "pandas": "pandas",
    "fast api": "fastapi",
    "lang chain": "langchain",
    "k8s": "kubernetes",
    "aws": "amazon web services",
    "gcp": "google cloud platform",
    "nlp": "natural language processing",
    "api": "apis",
    "c++": "cpp"
}

def normalize_skill(skill: str) -> str:
    if not skill: return ""
    cleaned = skill.lower().strip()
    fluff_words = [
        "fundamentals", "basics", "knowledge of", "experience with", 
        "familiarity with", "strong", "skills", "understanding of", 
        "hands-on", "working", "proficient in", "good", "programming", "development"
    ]
    for fluff in fluff_words:
        cleaned = cleaned.replace(fluff, "").strip()
    return SYNONYM_MAP.get(cleaned, cleaned)

def fuzzy_match_skills(required_skill: str, candidate_skills: list) -> bool:
    req = normalize_skill(required_skill)
    if not req: return False
        
    variations = [req]
    for key, val in SYNONYM_MAP.items():
        if req == key: variations.append(val)
        elif req == val: variations.append(key)
        
    for variant in variations:
        escaped_variant = re.escape(variant)
        variant_pattern = r'\b' + escaped_variant + r'(s|es)?\b'
        
        for cand_skill in candidate_skills:
            pos = normalize_skill(cand_skill)
            if not pos: continue
            
            if variant == pos: return True
            if re.search(variant_pattern, pos): return True
            escaped_pos = re.escape(pos)
            pos_pattern = r'\b' + escaped_pos + r'(s|es)?\b'
            if re.search(pos_pattern, variant): return True
            if not variant.isalnum() and variant in pos: return True
    return False

def calculate_hybrid_score(jd_data, resume_data, verdict_data):
    """
    Production-Grade Weighted Scoring Engine with Confidence Metric.
    """
    # 1. Clean Arrays
    core_clean = [s for s in jd_data.core_skills if s]
    tools_clean = [s for s in jd_data.tools_and_frameworks if s]
    pref_clean = [s for s in jd_data.preferred_skills if s]
    
    res_skills_clean = [s for s in resume_data.extracted_skills if s]
    res_tools_clean = [s for s in resume_data.extracted_tools if s]
    all_resume_possessions = list(set(res_skills_clean + res_tools_clean))

    # 2. Match Categories
    found_core, missing_core = [], []
    for req in core_clean:
        if fuzzy_match_skills(req, all_resume_possessions): found_core.append(req)
        else: missing_core.append(req)

    found_tools, missing_tools = [], []
    for req in tools_clean:
        if fuzzy_match_skills(req, all_resume_possessions): found_tools.append(req)
        else: missing_tools.append(req)

    found_pref, missing_pref = [], []
    for req in pref_clean:
        if fuzzy_match_skills(req, all_resume_possessions): found_pref.append(req)
        else: missing_pref.append(req)

    # 3. WEIGHTED SCORING MATH
    W_CORE = 35
    W_TOOLS = 20
    W_PREF = 5
    W_EXP = 15
    W_PROJ = 15
    W_EDU = 5
    W_QUAL = 5
    
    score_core = (len(found_core) / len(core_clean) * W_CORE) if core_clean else W_CORE
    score_tools = (len(found_tools) / len(tools_clean) * W_TOOLS) if tools_clean else W_TOOLS
    score_pref = (len(found_pref) / len(pref_clean) * W_PREF) if pref_clean else W_PREF
    
    score_exp = W_EXP if resume_data.experience_met else 0
    score_proj = W_PROJ if resume_data.relevant_projects else 0
    score_edu = W_EDU if resume_data.education_met else 0
    
    score_qual = W_QUAL
    if not resume_data.metrics_used: score_qual -= 2
    red_flags = len(verdict_data.red_flags) if verdict_data.red_flags else 0
    score_qual -= (red_flags * 1.5)
    score_qual = max(0, score_qual)
    
    total_score = score_core + score_tools + score_pref + score_exp + score_proj + score_edu + score_qual
    final_percentage = max(0, min(100, round(total_score)))

    # 4. RECRUITER CONFIDENCE CALCULATION
    confidence = "High"
    if red_flags >= 2 or not resume_data.experience_met:
        confidence = "Medium"
    if final_percentage < 50 or red_flags >= 3:
        confidence = "Low"
    
    all_found = found_core + found_tools + found_pref
    # We purposefully exclude preferred skills from 'Missing Skills' so we don't spam the UI
    all_missing = missing_core + missing_tools
    
    analysis_dict = {
        "strengths": all_found[:5] if all_found else ["General Technical Knowledge"],
        "missing_skills": all_missing,
        "recruiter_confidence": confidence
    }
    
    return analysis_dict, final_percentage