# backend/reasoner.py
from typing import Dict, Any, List
import uuid
import math

# Minimal internal KB: expand further as needed
CAREER_PROFILES = {
    "Machine Learning Engineer": {
        "subjects": {"math": 0.9, "computer_science": 0.8, "statistics": 0.8},
        "keywords": ["ml", "machine", "ai", "robot", "data"],
        "extracurriculars": ["robotics_club", "data_club"]
    },
    "Data Scientist": {
        "subjects": {"math": 0.85, "statistics": 0.9, "computer_science": 0.7},
        "keywords": ["data", "analysis", "visualization", "statistics", "kaggle"],
        "extracurriculars": ["data_club"]
    },
    "Software Engineer": {
        "subjects": {"computer_science": 0.9, "math": 0.7},
        "keywords": ["program", "coding", "software", "web", "app", "backend", "frontend"],
        "extracurriculars": ["coding_club", "hackathons"]
    },
    "Electrical Engineer": {
        "subjects": {"physics": 0.9, "math": 0.8},
        "keywords": ["electronics", "circuit", "embedded", "pcb"],
        "extracurriculars": ["electronics_club", "robotics_club"]
    },
    "Product Designer": {
        "subjects": {"art": 0.8, "design": 0.9},
        "keywords": ["design", "ui", "ux", "creative", "prototype"],
        "extracurriculars": ["design_club", "arts"]
    },
    "Business Analyst": {
        "subjects": {"math": 0.6, "economics": 0.8},
        "keywords": ["business", "analytics", "excel", "finance", "market"],
        "extracurriculars": ["debate", "entrepreneur_club"]
    },
}

def _norm(v, mn=0, mx=100):
    if v is None: return 0.0
    try:
        f = float(v)
    except:
        return 0.0
    if f < mn: f = mn
    if f > mx: f = mx
    return (f - mn) / (mx - mn) if mx != mn else 0.0

def extract_features(profile: Dict[str, Any]) -> Dict[str, Any]:
    features = {}
    # subjects from latest academic_history
    subjects = {}
    if profile.get("academic_history"):
        try:
            entries = sorted(profile["academic_history"], key=lambda x: x.get("year", 0))
            latest = entries[-1]
        except Exception:
            latest = profile["academic_history"][-1]
        for s, val in latest.get("subjects", {}).items():
            subjects[s.lower()] = _norm(val)
    features["subjects"] = subjects

    # interests keywords from free-text fields
    text = ""
    if profile.get("interests"):
        text += " " + (profile["interests"].get("text_answers") or "")
        # riasec keys will be copied if present
        features["riasec"] = {k: float(v) for k, v in (profile["interests"].get("riasec_scores") or {}).items()}
    else:
        features["riasec"] = {}

    # tokenize text (very simple)
    import re
    tokens = re.findall(r"[a-zA-Z0-9\+]+", text.lower())
    features["interest_tokens"] = set(tokens)

    # aptitudes
    features["aptitudes"] = {k.lower(): _norm(v) for k, v in (profile.get("aptitude_tests") or {}).items()}

    # extracurriculars
    ecs = profile.get("extracurriculars") or []
    features["ecs"] = set([e.get("type", "").lower() for e in ecs if e.get("type")])

    # personality (big5)
    features["big5"] = {k: float(v) for k, v in (profile.get("personality", {}).get("big5") or {}).items()}

    return features

def score_against(career_profile: Dict[str, Any], features: Dict[str, Any]) -> (float, Dict[str, float]):
    # weights (tunable)
    w_subj = 0.4
    w_keyword = 0.25
    w_apt = 0.2
    w_ec = 0.1
    w_personality = 0.05

    # subject match: average over required subjects
    subj_scores = []
    for s, req in career_profile.get("subjects", {}).items():
        subj_scores.append(features["subjects"].get(s.lower(), 0.0) * req)
    subj_score = sum(subj_scores)/len(subj_scores) if subj_scores else 0.0

    # keyword overlap
    kws = set([k.lower() for k in career_profile.get("keywords", [])])
    token_overlap = len(kws & features["interest_tokens"])
    keyword_score = token_overlap / max(1, len(kws))

    # aptitude: average of aptitudes mentioned in profile (if any)
    apt_vals = list(features["aptitudes"].values())
    apt_score = sum(apt_vals)/len(apt_vals) if apt_vals else 0.0

    # extracurricular match
    ecs_req = set([e.lower() for e in career_profile.get("extracurriculars", [])])
    ecs_score = len(ecs_req & features["ecs"]) / max(1, len(ecs_req)) if ecs_req else 0.0

    # personality heuristic (prefer high openness for creative/research)
    big5 = features.get("big5", {})
    person_score = 0.0
    if big5:
        person_score = (big5.get("O", 0) + big5.get("C", 0))/2 if "research" in " ".join(career_profile.get("keywords", [])).lower() else big5.get("A", 0)

    raw = (w_subj*subj_score + w_keyword*keyword_score + w_apt*apt_score + w_ec*ecs_score + w_personality*person_score)
    raw = max(0.0, min(1.0, raw))
    comps = {
        "subj_score": subj_score,
        "keyword_score": keyword_score,
        "apt_score": apt_score,
        "ecs_score": ecs_score,
        "personality_score": person_score
    }
    return raw, comps

def generate_plan(career_name: str, score: float) -> Dict[str, Any]:
    # Basic templated roadmap (12 months broken into 4 blocks)
    skills_map = {
        "Machine Learning Engineer": ["Python", "Linear Algebra", "Statistics", "ML frameworks"],
        "Data Scientist": ["Python", "Statistics", "Data Visualization", "SQL"],
        "Software Engineer": ["Programming", "Data Structures & Algorithms", "Git", "Testing"],
        "Electrical Engineer": ["Circuit Theory", "Embedded Systems", "PCB basics"],
        "Product Designer": ["Design tools (Figma)", "User Research", "Prototyping"],
        "Business Analyst": ["Excel", "Business Analytics", "Presentation"]
    }
    skills = skills_map.get(career_name, ["Domain fundamentals", "Project work"])
    roadmap = {
        "month_1-3": [f"Learn: {skills[0]}", "Do 1 small guided exercise/project"],
        "month_4-6": [f"Learn: {skills[1]}", "Make 1 portfolio item"],
        "month_7-9": [f"Learn: {skills[2]}", "Build medium project / internship application"],
        "month_10-12": [f"Polish portfolio, apply to internships / competitions", "Prepare short demo/presentation"]
    }
    gaps = []
    if score < 0.4:
        gaps.append("Needs to strengthen fundamentals and interest clarity.")
    elif score < 0.7:
        gaps.append("Work on practical projects and some domain knowledge.")
    else:
        gaps.append("Minor gaps — build projects and internships to increase employability.")
    return {
        "required_skills": skills,
        "one_year_roadmap": roadmap,
        "gaps": gaps,
        "suggested_degrees": ["Relevant Bachelor's degree / Diploma"],
        "starting_salary_range": {"currency": "LOCAL", "min": int(200000*(0.5+score)), "max": int(700000*(0.6+score))},
        "job_titles": [f"{career_name} - Junior", f"{career_name} - Intern"]
    }

def recommend(profile: Dict[str, Any], top_k: int = 5) -> Dict[str, Any]:
    # ensure student_id
    profile.setdefault("student_id", str(uuid.uuid4()))
    missing = []
    if not profile.get("demographics"):
        missing.append("demographics")
    if not profile.get("academic_history"):
        missing.append("academic_history")
    if not profile.get("interests"):
        missing.append("interests")

    features = extract_features(profile)
    scored = []
    for cname, cprof in CAREER_PROFILES.items():
        score, comps = score_against(cprof, features)
        gen = generate_plan(cname, score)
        scored.append({
            "career": cname,
            "confidence": round(score, 3),
            "one_line_reason": f"Matched on subjects/keywords/aptitudes (score {score:.2f})",
            "key_strengths": [k for k,v in comps.items() if v>0.0],
            "gaps": gen["gaps"],
            "required_skills": gen["required_skills"],
            "recommended_courses": [f"Intro to {s}" for s in gen["required_skills"][:3]],
            "one_year_roadmap": gen["one_year_roadmap"],
            "suggested_degrees": gen["suggested_degrees"],
            "starting_salary_range": gen["starting_salary_range"],
            "job_titles": gen["job_titles"],
            "internal_component_scores": comps
        })
    scored_sorted = sorted(scored, key=lambda x: x["confidence"], reverse=True)
    top = scored_sorted[:top_k]
    summary_text = ("Top recommendations: " + ", ".join([t["career"] for t in top]) +
                    ". Use the roadmaps and small projects to validate fit.")
    actionable = [
        "Take the 3-month foundational course suggested.",
        "Build 1 small portfolio project in top career domain.",
        "Get feedback from mentor/teacher and provide feedback here."
    ]
    assessments = [
        "Project: build a simple (domain) project in 2-4 weeks.",
        "Self-test: score >= 70% on online domain test (teacher evaluated).",
        "Presentation: prepare 10-minute demo of your work."
    ]
    return {
        "recommendations": top,
        "summary_text": summary_text,
        "actionable_next_steps": actionable,
        "assessment_to_validate": assessments,
        "missing_info": missing
    }
