# ui/app.py
"""
Enhanced Streamlit UI for AI Career Advisor
- Perfect color contrast for all elements
- Fixed JSON display with white text on black background
- Corrected recommendation card layout
- Professional styling throughout
"""

import streamlit as st
import uuid
import json
import datetime
from pathlib import Path
from typing import Dict, Any
import os

import sys
sys.path.append(str(Path(__file__).resolve().parents[1]))  # Add project root

from backend import db
from backend.models import llm_handler

# -----------------------
# Page config & CSS
# -----------------------
st.set_page_config(
    page_title="AI Career Advisor", 
    layout="wide", 
    initial_sidebar_state="expanded",
    page_icon="🎯"
)

PAGE_CSS = """
<style>
/* Main app background - Soft professional gradient */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #e0e7ff 0%, #ddd6fe 30%, #fae8ff 60%, #fce7f3 100%);
    animation: gradientShift 20s ease infinite;
    background-size: 300% 300%;
}

@keyframes gradientShift {
    0% { background-position: 0% 50%; }
    25% { background-position: 50% 100%; }
    50% { background-position: 100% 50%; }
    75% { background-position: 50% 0%; }
    100% { background-position: 0% 50%; }
}

/* Main content area - Solid white for clarity */
.main .block-container {
    background: #ffffff;
    border-radius: 24px;
    padding: 2.5rem;
    margin: 1rem;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15), 
                0 0 40px rgba(99, 102, 241, 0.1);
    border: 2px solid rgba(99, 102, 241, 0.2);
    min-height: 85vh;
    transition: all 0.4s ease;
}

.main .block-container:hover {
    box-shadow: 0 25px 70px rgba(0, 0, 0, 0.3), 
                0 0 60px rgba(139, 92, 246, 0.2),
                inset 0 1px 0 rgba(255, 255, 255, 0.5);
}

/* Force ALL text in main content to be dark and visible */
.main .block-container * {
    color: #1a202c !important;
}

/* Headers with high contrast */
h1, h2, h3, h4, h5, h6 {
    color: #1a202c !important;
    font-weight: 700;
}

h1 {
    border-bottom: 3px solid #3182ce;
    padding-bottom: 10px;
    color: #1a202c !important;
}

h2 {
    color: #1a202c !important;
    border-left: 4px solid #3182ce;
    padding-left: 12px;
    margin-top: 1.5rem;
}

h3 {
    color: #1a202c !important;
    margin-top: 1.2rem;
}

/* Paragraph and general text */
p, div, span, li {
    color: #2d3748 !important;
}

/* Card styling with solid background */
.card {
    background: #ffffff;
    border-radius: 20px;
    padding: 32px;
    margin: 25px 0;
    border: 2px solid #e0e7ff;
    position: relative;
    box-shadow: 0 8px 25px rgba(0,0,0,0.1), 
                0 4px 12px rgba(99, 102, 241, 0.1);
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 5px;
    height: 100%;
    border-radius: 20px 0 0 20px;
    background: linear-gradient(180deg, #6366f1, #8b5cf6, #a855f7);
    z-index: 0;
    transition: opacity 0.4s ease;
}

.card:hover {
    transform: translateY(-5px);
    box-shadow: 0 12px 35px rgba(0,0,0,0.15), 
                0 6px 18px rgba(99, 102, 241, 0.2);
    border-color: #c7d2fe;
}

.card:hover::before {
    width: 8px;
}

.card-title {
    font-size: 26px;
    font-weight: 800;
    background: linear-gradient(135deg, #667eea, #764ba2);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 12px;
}

.card-sub {
    font-size: 17px;
    color: #4a5568 !important;
    line-height: 1.7;
    margin-bottom: 18px;
}

/* Badges with vibrant modern gradients */
.badge {
    display: inline-block;
    background: linear-gradient(135deg, #6366f1, #8b5cf6, #a855f7);
    color: white !important;
    padding: 11px 22px;
    border-radius: 30px;
    font-weight: 700;
    font-size: 14px;
    margin: 6px 10px 12px 0;
    box-shadow: 0 4px 15px rgba(139, 92, 246, 0.4);
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    border: 2px solid rgba(255, 255, 255, 0.3);
}

.badge:hover {
    transform: translateY(-3px) scale(1.08);
    box-shadow: 0 8px 25px rgba(139, 92, 246, 0.5);
    background: linear-gradient(135deg, #8b5cf6, #a855f7, #ec4899);
}

/* Enhanced Roadmap styling */
.roadmap {
    background: #f8fafc;
    border-radius: 16px;
    padding: 25px;
    margin: 20px 0;
    border: 2px solid #e0e7ff;
    border-left: 5px solid #8b5cf6;
    position: relative;
    box-shadow: 0 4px 12px rgba(0,0,0,0.06);
    transition: all 0.3s ease;
}

.roadmap:hover {
    transform: translateX(5px);
    box-shadow: 0 8px 25px rgba(0,0,0,0.12);
}

.roadmap h4 {
    color: #1a202c !important;
    margin-bottom: 15px;
    font-weight: 800;
    font-size: 18px;
}

/* FORM ELEMENTS - Enhanced styling */
.stTextInput > label, 
.stNumberInput > label, 
.stSelectbox > label,
.stSlider > label,
.stTextArea > label {
    color: #1a202c !important;
    font-weight: 700 !important;
    font-size: 16px !important;
    margin-bottom: 10px !important;
    background: linear-gradient(135deg, #667eea, #764ba2);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.stTextInput input,
.stNumberInput input,
.stSelectbox select,
.stTextArea textarea {
    border: 2px solid #e2e8f0 !important;
    border-radius: 12px !important;
    padding: 14px !important;
    background: linear-gradient(145deg, #ffffff 0%, #f8f9fc 100%) !important;
    color: #1a202c !important;
    font-size: 15px !important;
    font-weight: 500 !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05) !important;
}

.stTextInput input:focus,
.stNumberInput input:focus,
.stSelectbox select:focus,
.stTextArea textarea:focus {
    border-color: #667eea !important;
    box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.15), 0 4px 12px rgba(0,0,0,0.1) !important;
    background: #ffffff !important;
    transform: translateY(-1px);
}

/* Enhanced Sliders */
.stSlider [data-testid="stMarkdown"] {
    color: #1a202c !important;
    font-weight: 700 !important;
    font-size: 15px !important;
}

.stSlider [data-testid="stThumbValue"] {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    color: white !important;
    font-weight: 800 !important;
    padding: 4px 10px !important;
    border-radius: 8px !important;
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3) !important;
}

.stSlider [role="slider"] {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
}

/* Enhanced Button styling with new gradient */
.stButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6, #a855f7);
    color: white !important;
    border: none;
    border-radius: 14px;
    padding: 16px 32px;
    font-weight: 700;
    font-size: 16px;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 6px 20px rgba(139, 92, 246, 0.4);
    position: relative;
    overflow: hidden;
    border: 2px solid rgba(255, 255, 255, 0.2);
}

.stButton > button::before {
    content: '';
    position: absolute;
    top: 50%;
    left: 50%;
    width: 0;
    height: 0;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.3);
    transform: translate(-50%, -50%);
    transition: width 0.6s, height 0.6s;
}

.stButton > button:hover::before {
    width: 300px;
    height: 300px;
}

.stButton > button:hover {
    transform: translateY(-4px) scale(1.02);
    box-shadow: 0 10px 35px rgba(139, 92, 246, 0.6);
    background: linear-gradient(135deg, #8b5cf6, #a855f7, #ec4899);
    border-color: rgba(255, 255, 255, 0.4);
}

/* Enhanced Sidebar styling with solid dark background */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1e293b 0%, #334155 50%, #475569 100%);
    box-shadow: 4px 0 20px rgba(0, 0, 0, 0.2);
    border-right: 2px solid rgba(99, 102, 241, 0.3);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

[data-testid="stSidebar"] h1 {
    color: white !important;
    border-bottom: 3px solid transparent;
    background: linear-gradient(90deg, #667eea, #764ba2, #f093fb);
    background-size: 100% 3px;
    background-repeat: no-repeat;
    background-position: bottom;
    padding-bottom: 12px;
}

[data-testid="stSidebar"] .stRadio label {
    color: white !important;
    font-weight: 700;
    padding: 12px 16px;
    font-size: 16px;
    transition: all 0.3s ease;
    border-radius: 8px;
    margin: 4px 0;
}

[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(102, 126, 234, 0.2) !important;
    color: #90cdf4 !important;
    transform: translateX(8px);
    box-shadow: 0 2px 8px rgba(0,0,0,0.2);
}

/* Enhanced Alert messages */
.stAlert {
    border-radius: 12px;
    border: 2px solid;
    padding: 18px;
    color: #1a202c !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    transition: all 0.3s ease;
}

.stAlert:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 18px rgba(0,0,0,0.15);
}

.stSuccess {
    background: linear-gradient(145deg, #f0fff4 0%, #e6fffa 100%) !important;
    border-color: #68d391 !important;
    color: #22543d !important;
}

.stInfo {
    background: linear-gradient(145deg, #ebf8ff 0%, #e6f2ff 100%) !important;
    border-color: #667eea !important;
    color: #2c5282 !important;
}

.stWarning {
    background: linear-gradient(145deg, #fffaf0 0%, #fef5e7 100%) !important;
    border-color: #f6ad55 !important;
    color: #744210 !important;
}

.stError {
    background: linear-gradient(145deg, #fed7d7 0%, #ffd6d6 100%) !important;
    border-color: #fc8181 !important;
    color: #c53030 !important;
}

/* PROFILE PREVIEW JSON - Dark theme with vibrant syntax */
[data-testid="stJson"] {
    border: 3px solid transparent !important;
    background-clip: padding-box !important;
    position: relative !important;
    border-radius: 16px !important;
    padding: 20px !important;
    background: #1a1a2e !important; /* Dark blue-black background */
    box-shadow: 0 8px 25px rgba(0,0,0,0.3), inset 0 1px 0 rgba(255,255,255,0.05) !important;
}

[data-testid="stJson"]::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    border-radius: 16px;
    padding: 3px;
    background: linear-gradient(135deg, #667eea, #764ba2, #f093fb);
    -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
    z-index: -1;
}

[data-testid="stJson"] * {
    color: #e0e0e0 !important; /* Light gray text */
    font-family: 'Consolas', 'Monaco', 'Courier New', monospace !important;
    background: transparent !important;
}

/* Override any specific JSON element colors */
[data-testid="stJson"] span {
    color: #ffffff !important;
    background: #000000 !important;
}

[data-testid="stJson"] div {
    color: #ffffff !important;
    background: #000000 !important;
}

[data-testid="stJson"] pre {
    color: #ffffff !important;
    background: #000000 !important;
}

/* Enhanced JSON syntax highlighting */
[data-testid="stJson"] .json-key {
    color: #82aaff !important; /* Vivid blue for keys */
    background: transparent !important;
    font-weight: 700;
}

[data-testid="stJson"] .json-string {
    color: #89ddff !important; /* Cyan for strings */
    background: transparent !important;
}

[data-testid="stJson"] .json-number {
    color: #f78c6c !important; /* Orange for numbers */
    background: transparent !important;
    font-weight: 700;
}

[data-testid="stJson"] .json-boolean {
    color: #ff5370 !important; /* Pink for booleans */
    background: transparent !important;
    font-weight: 700;
}

[data-testid="stJson"] .json-null {
    color: #c792ea !important; /* Purple for null */
    background: transparent !important;
    font-weight: 700;
}

/* Enhanced Expander styling */
.streamlit-expanderHeader {
    background: linear-gradient(135deg, #f7fafc 0%, #e6f2ff 100%) !important;
    color: #1a202c !important;
    font-weight: 700 !important;
    border: 2px solid transparent !important;
    border-radius: 12px !important;
    padding: 14px 18px !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08) !important;
}

.streamlit-expanderHeader:hover {
    background: linear-gradient(135deg, #e6f2ff 0%, #d6e6ff 100%) !important;
    transform: translateX(5px) !important;
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.15) !important;
}

.streamlit-expanderContent {
    background: linear-gradient(145deg, #ffffff 0%, #f8f9fc 100%) !important;
    color: #1a202c !important;
    border: 2px solid #e6f2ff !important;
    border-top: none !important;
    border-radius: 0 0 12px 12px !important;
    padding: 15px !important;
}

/* Enhanced Tabs styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}

.stTabs [data-baseweb="tab"] {
    background: linear-gradient(145deg, #f7fafc 0%, #e6f2ff 100%) !important;
    color: #1a202c !important;
    font-weight: 700 !important;
    border: 2px solid #e2e8f0 !important;
    border-radius: 12px 12px 0 0 !important;
    padding: 14px 24px !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05) !important;
}

.stTabs [data-baseweb="tab"]:hover {
    background: linear-gradient(145deg, #e6f2ff 0%, #d6e6ff 100%) !important;
    transform: translateY(-2px) !important;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    color: white !important;
    border-color: transparent !important;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4) !important;
}

/* Custom spacing */
.section-spacing {
    margin: 30px 0;
}

.divider {
    border: 0;
    height: 4px;
    background: linear-gradient(90deg, #667eea, #764ba2, #f093fb, #667eea);
    background-size: 200% 100%;
    animation: gradientMove 3s ease infinite;
    margin: 2.5rem 0;
    border-radius: 4px;
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
}

@keyframes gradientMove {
    0% { background-position: 0% 0%; }
    50% { background-position: 100% 0%; }
    100% { background-position: 0% 0%; }
}

/* Home page specific */
.home-header {
    text-align: center;
    margin-bottom: 40px;
}

.quick-start-box {
    background: #ffffff;
    padding: 30px;
    border-radius: 16px;
    border: 2px solid #e0e7ff;
    border-left: 5px solid #6366f1;
    position: relative;
    margin: 20px 0;
    height: 100%;
    box-shadow: 0 6px 16px rgba(0,0,0,0.06);
    transition: all 0.3s ease;
}

.quick-start-box:hover {
    transform: translateY(-6px) scale(1.02);
    box-shadow: 0 15px 40px rgba(0,0,0,0.15), 0 0 30px rgba(139, 92, 246, 0.15);
}

.quick-start-box h3 {
    color: #1a202c !important;
    margin-bottom: 15px;
    border-bottom: 2px solid #e2e8f0;
    padding-bottom: 10px;
}

.quick-start-box ul {
    color: #2d3748 !important;
    margin-left: 20px;
}

.quick-start-box li {
    color: #2d3748 !important;
    margin-bottom: 10px;
    line-height: 1.6;
    font-size: 14px;
}

/* Enhanced Form section styling with solid background */
.form-section {
    background: #ffffff;
    padding: 35px;
    border-radius: 20px;
    margin: 30px 0;
    border: 2px solid #e0e7ff;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.08);
    position: relative;
}

.form-section::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 5px;
    height: 100%;
    border-radius: 20px 0 0 20px;
    background: linear-gradient(180deg, #6366f1, #8b5cf6, #a855f7);
    z-index: 0;
}

.form-section h3 {
    color: #1a202c !important;
    margin-bottom: 25px;
    border-bottom: 4px solid transparent;
    background: linear-gradient(90deg, #6366f1, #8b5cf6, #a855f7, #ec4899);
    background-size: 100% 4px;
    background-repeat: no-repeat;
    background-position: bottom;
    padding-bottom: 15px;
    font-size: 24px;
    font-weight: 800;
}

/* Required field indicator */
.required-field::after {
    content: " *";
    color: #e53e3e;
    font-weight: bold;
}

/* Help text styling */
.help-text {
    color: #718096 !important;
    font-size: 13px !important;
    font-style: italic;
    margin-top: 5px !important;
}

/* Enhanced Skills container */
.skills-container {
    background: #f8fafc;
    padding: 20px;
    border-radius: 12px;
    margin: 20px 0;
    border: 2px solid #e0e7ff;
    box-shadow: 0 3px 10px rgba(0,0,0,0.04);
    transition: all 0.3s ease;
}

.skills-container:hover {
    box-shadow: 0 6px 18px rgba(0,0,0,0.08);
    transform: translateY(-2px);
}

.skill-badge {
    display: inline-block;
    background: linear-gradient(135deg, #e6f2ff, #f0e6ff);
    color: #2d3748 !important;
    padding: 8px 16px;
    border-radius: 20px;
    font-weight: 700;
    font-size: 13px;
    margin: 5px;
    border: 2px solid transparent;
    background-clip: padding-box;
    position: relative;
    transition: all 0.3s ease;
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.15);
}

.skill-badge::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    border-radius: 20px;
    padding: 2px;
    background: linear-gradient(135deg, #667eea, #764ba2);
    -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
    z-index: -1;
}

.skill-badge:hover {
    transform: translateY(-2px) scale(1.05);
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.25);
}

/* Progress and loading */
.stSpinner > div {
    border-color: #3182ce !important;
}

/* Make sure all markdown text is visible */
[data-testid="stMarkdown"] {
    color: #1a202c !important;
}

[data-testid="stMarkdown"] p, 
[data-testid="stMarkdown"] li, 
[data-testid="stMarkdown"] span {
    color: #2d3748 !important;
}

/* Recommendation action buttons */
.action-buttons {
    display: flex;
    gap: 10px;
    margin-top: 20px;
    flex-wrap: wrap;
}

/* Enhanced Profile history items */
.profile-item {
    background: linear-gradient(145deg, #ffffff 0%, #f7fafc 100%);
    padding: 25px;
    border-radius: 16px;
    margin: 20px 0;
    border: 2px solid #e6f2ff;
    box-shadow: 0 6px 18px rgba(0,0,0,0.08);
    transition: all 0.3s ease;
}

.profile-item:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 25px rgba(0,0,0,0.12);
}

.profile-item h4 {
    color: #1a202c !important;
    margin-bottom: 12px;
    font-weight: 800;
    font-size: 18px;
}

/* Ensure all text in dataframes is visible */
[data-testid="stDataFrame"] * {
    color: #1a202c !important;
}

/* Radio button selected state enhancement */
[data-testid="stSidebar"] [role="radiogroup"] [aria-checked="true"] {
    background: #3182ce !important;
    color: white !important;
}
</style>
"""
st.markdown(PAGE_CSS, unsafe_allow_html=True)

# -----------------------
# Helpers
# -----------------------
def init():
    """Initialize session state"""
    if 'initialized' not in st.session_state:
        db.init_db()
        st.session_state.step = 1
        st.session_state.profile = {}
        st.session_state.last_result = None
        st.session_state.status = ""
        st.session_state.initialized = True

def save_profile_to_db(profile: Dict[str, Any]):
    """Save profile to database"""
    student_id = profile.get("student_id") or str(uuid.uuid4())
    name = profile.get("demographics", {}).get("name", "Student")
    age = profile.get("demographics", {}).get("age", 17)
    db.init_db()
    db.save_student_input(student_id, name, int(age), profile)
    return student_id

def call_reasoner_and_store(profile: Dict[str, Any]):
    """Get recommendations and store results"""
    result = llm_handler.ask(profile)
    sid = profile.get("student_id")
    if not sid:
        sid = save_profile_to_db(profile)
        profile["student_id"] = sid
    db.save_student_output(sid, result)
    return result

def render_recommendation_card(rec: Dict[str, Any], idx: int = 0):
    """Render a recommendation card with proper styling"""
    career = rec.get("career", "Unknown Career")
    conf = rec.get("confidence", 0.0)
    reason = rec.get("one_line_reason", "No reason provided")
    skills = rec.get("required_skills", [])
    roadmap = rec.get("one_year_roadmap", {})
    gaps = rec.get("gaps", [])
    job_titles = rec.get("job_titles", [])
    salary = rec.get("starting_salary_range", {})
    
    # Fix potential data issues
    if not isinstance(skills, list):
        skills = []
    if not isinstance(gaps, list):
        gaps = []
    if not isinstance(job_titles, list):
        job_titles = []

    with st.container():
        # Header with card opening
        st.markdown(f'''<div class="card">
        <div class="card-title">{idx+1}. {career}</div>
        <div class="card-sub">{reason}</div>
        </div>''', unsafe_allow_html=True)
        
        # Badges - Fixed layout
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f'<span class="badge">Confidence: {conf:.1%}</span>', unsafe_allow_html=True)
        with col2:
            roles_text = ", ".join(job_titles[:2]) if job_titles else "Various Roles"
            st.markdown(f'<span class="badge">Roles: {roles_text}</span>', unsafe_allow_html=True)
        with col3:
            min_salary = salary.get('min', 'N/A')
            max_salary = salary.get('max', 'N/A')
            currency = salary.get('currency', 'LOCAL')
            salary_text = f"{currency} {min_salary}-{max_salary}"
            st.markdown(f'<span class="badge">Salary: {salary_text}</span>', unsafe_allow_html=True)

        # Key Skills - Fixed display
        if skills:
            st.markdown("**🛠 Key Skills:**")
            skills_html = '<div class="skills-container">' + "".join([f'<span class="skill-badge">{skill}</span>' for skill in skills[:8]]) + '</div>'
            st.markdown(skills_html, unsafe_allow_html=True)

        # Roadmap - Fixed display
        if roadmap and isinstance(roadmap, dict):
            st.markdown('<div class="roadmap"><strong>🎯 One-Year Roadmap</strong></div>', unsafe_allow_html=True)
            
            # Display roadmap quarters in a structured way
            for quarter, tasks in list(roadmap.items())[:4]:
                if tasks and isinstance(tasks, list):
                    with st.expander(f"**{quarter.replace('_', ' ').title()}**"):
                        for i, task in enumerate(tasks[:4]):  # Limit to 4 tasks per quarter
                            if task and task.strip():
                                st.markdown(f"• {task}")
                else:
                    with st.expander(f"**{quarter.replace('_', ' ').title()}**"):
                        st.markdown("• No specific tasks defined for this period")

        # Skill Gaps - Fixed display
        if gaps:
            st.markdown("**📊 Areas for Improvement**")
            for gap in gaps[:4]:  # Limit to 4 gaps
                if gap and gap.strip():
                    st.markdown(f"• {gap}")

        # Action Buttons - Fixed layout
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.download_button(
                f"📥 Download {career} Report",
                data=json.dumps(rec, indent=2),
                file_name=f"{career.replace(' ', '_')}_recommendation.json",
                mime="application/json",
                use_container_width=True
            )
        with col2:
            if st.button(f"👍 Helpful", key=f"up_{idx}_{career}", use_container_width=True):
                db.save_feedback(
                    st.session_state.profile.get("student_id", ""), 
                    1, 
                    f"Liked: {career}", 
                    rec
                )
                st.success("Thank you for your feedback!")
        with col3:
            if st.button(f"👎 Not Helpful", key=f"down_{idx}_{career}", use_container_width=True):
                db.save_feedback(
                    st.session_state.profile.get("student_id", ""), 
                    0, 
                    f"Disliked: {career}", 
                    rec
                )
                st.warning("We'll use your feedback to improve.")

        st.markdown("---")

# -----------------------
# Sidebar Navigation
# -----------------------
init()
st.sidebar.markdown('<div class="sidebar-content">', unsafe_allow_html=True)
st.sidebar.title("🎯 AI Career Advisor")
st.sidebar.markdown("---")

menu = st.sidebar.radio(
    "Navigate to:",
    ["🏠 Home", "📝 Create Profile", "🚀 Get Recommendations", "📊 History & Feedback", "ℹ️ About"],
    key="navigation"
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 💡 Need Help?")
st.sidebar.info("Fill out your profile completely for the best recommendations!")
st.sidebar.markdown('</div>', unsafe_allow_html=True)

# -----------------------
# Home Page
# -----------------------
if menu == "🏠 Home":
    st.markdown('<div class="home-header">', unsafe_allow_html=True)
    st.title("🎯 Welcome to AI Career Advisor")
    st.markdown("### Your Personal Career Guidance Assistant")
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("""
    <div style='text-align: center; margin-bottom: 40px;'>
    <p style='font-size: 18px; line-height: 1.8; color: #2d3748; font-weight: 500;'>
    🌟 Discover your ideal career path based on your unique profile, skills, and interests. 
    Get personalized recommendations with actionable roadmaps - all while maintaining your privacy. 🔒
    </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Center the image
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        try:
            image_path = Path(__file__).parent.parent / "career.png"
            if image_path.exists():
                st.image(str(image_path), width=150)
            else:
                st.markdown("<h1 style='text-align: center; font-size: 100px;'>🎯</h1>", unsafe_allow_html=True)
        except:
            st.markdown("<h1 style='text-align: center; font-size: 100px;'>🎯</h1>", unsafe_allow_html=True)
    
    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    
    # Quick Start Guide
    st.markdown("### 🚀 Quick Start Guide")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="quick-start-box">
        <h3>1. 📝 Create Profile</h3>
        <ul>
        <li>Fill in your personal details</li>
        <li>Add academic scores</li>
        <li>Describe your interests</li>
        <li>Save your profile</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="quick-start-box">
        <h3>2. 🚀 Get Recommendations</h3>
        <ul>
        <li>Load your saved profile</li>
        <li>Generate career suggestions</li>
        <li>Review detailed analysis</li>
        <li>Download your roadmap</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="quick-start-box">
        <h3>3. 📊 Track Progress</h3>
        <ul>
        <li>View recommendation history</li>
        <li>Provide feedback</li>
        <li>Monitor your growth</li>
        <li>Update your profile</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)

# -----------------------
# Create Profile Page
# -----------------------
elif menu == "📝 Create Profile":
    st.title("📝 Create / Edit Student Profile")
    st.info("🎯 Complete your profile below for personalized career recommendations. Hover over fields for guidance.")
    
    with st.form("profile_form", clear_on_submit=False):
        # Personal Information Section
        st.markdown("### 👤 Personal Information")
        
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input(
                "Full Name *",
                value=st.session_state.profile.get("demographics", {}).get("name", ""),
                help="Enter your full name as it appears officially"
            )
            age = st.number_input(
                "Age *", 
                min_value=10, 
                max_value=60, 
                value=int(st.session_state.profile.get("demographics", {}).get("age", 17)),
                help="Your current age"
            )
            
        with col2:
            location = st.text_input(
                "Location",
                value=st.session_state.profile.get("demographics", {}).get("location", ""),
                help="Your city or region"
            )
            education_level = st.selectbox(
                "Education Level *",
                ["Class 9", "Class 10", "Class 11", "Class 12", "Undergraduate", "Graduate", "Other"],
                index=3,
                help="Your current education level"
            )
        
        student_id = st.text_input(
            "Student ID (Optional)",
            value=st.session_state.profile.get("student_id", ""),
            help="Leave blank to auto-generate an ID"
        )
        
        st.markdown("---")
        
        # Academic Performance Section
        st.markdown("### 📚 Academic Performance")
        st.markdown("**Rate your proficiency in each subject (0-100):**")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("#### Mathematics & Sciences")
            math = st.slider("Mathematics", 0, 100, 
                           int(st.session_state.profile.get("academic_history", [{}])[0].get("subjects", {}).get("math", 80)),
                           key="math_slider")
            physics = st.slider("Physics", 0, 100, 
                              int(st.session_state.profile.get("academic_history", [{}])[0].get("subjects", {}).get("physics", 70)),
                              key="physics_slider")
        
        with col2:
            st.markdown("#### Sciences & Technology")
            chemistry = st.slider("Chemistry", 0, 100, 
                                int(st.session_state.profile.get("academic_history", [{}])[0].get("subjects", {}).get("chemistry", 60)),
                                key="chemistry_slider")
            computer_science = st.slider("Computer Science", 0, 100, 
                                       int(st.session_state.profile.get("academic_history", [{}])[0].get("subjects", {}).get("computer_science", 75)),
                                       key="cs_slider")
        
        with col3:
            st.markdown("#### Languages & Biology")
            english = st.slider("English", 0, 100, 
                              int(st.session_state.profile.get("academic_history", [{}])[0].get("subjects", {}).get("english", 70)),
                              key="english_slider")
            biology = st.slider("Biology", 0, 100, 
                              int(st.session_state.profile.get("academic_history", [{}])[0].get("subjects", {}).get("biology", 50)),
                              key="biology_slider")
        
        st.markdown("---")
        
        # Interests & Aptitude Section
        st.markdown("### 💡 Interests & Aptitude")
        
        interests_text = st.text_area(
            "Describe Your Interests & Passions *",
            value=st.session_state.profile.get("interests", {}).get("text_answers", "I enjoy coding, problem-solving, and building innovative projects."),
            height=120,
            help="What activities do you enjoy? What subjects interest you most? What are your hobbies and passions?"
        )
        
        st.markdown("#### 🎭 RIASEC Personality Assessment")
        st.markdown("Rate yourself on each dimension (0-10):")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            realistic = st.slider("**Realistic** (Hands-on, Practical)", 0, 10, 
                                int(st.session_state.profile.get("interests", {}).get("riasec_scores", {}).get("R", 7)),
                                help="Enjoy working with tools, machines, animals")
        with col2:
            investigative = st.slider("**Investigative** (Analytical, Curious)", 0, 10, 
                                    int(st.session_state.profile.get("interests", {}).get("riasec_scores", {}).get("I", 8)),
                                    help="Enjoy research, analysis, problem-solving")
        with col3:
            artistic = st.slider("**Artistic** (Creative, Expressive)", 0, 10, 
                               int(st.session_state.profile.get("interests", {}).get("riasec_scores", {}).get("A", 4)),
                               help="Enjoy creative arts, writing, design")
        
        st.markdown("#### 🧠 Aptitude Scores")
        st.markdown("Rate your abilities (0-100):")
        
        apt_col1, apt_col2, apt_col3 = st.columns(3)
        with apt_col1:
            logical = st.number_input("**Logical Reasoning**", 0, 100, 
                                    int(st.session_state.profile.get("aptitude_tests", {}).get("logical", 80)),
                                    help="Problem-solving and analytical thinking")
        with apt_col2:
            numerical = st.number_input("**Numerical Ability**", 0, 100, 
                                      int(st.session_state.profile.get("aptitude_tests", {}).get("numerical", 80)),
                                      help="Working with numbers and calculations")
        with apt_col3:
            verbal = st.number_input("**Verbal Skills**", 0, 100, 
                                   int(st.session_state.profile.get("aptitude_tests", {}).get("verbal", 60)),
                                   help="Language comprehension and expression")
        
        extracurriculars = st.text_input(
            "**Extracurricular Activities**",
            value="robotics_club, hackathons, programming" if not st.session_state.profile.get("extracurriculars") else ", ".join([e.get("type", "") for e in st.session_state.profile.get("extracurriculars", [])]),
            help="List your activities separated by commas (e.g., sports, clubs, volunteering, projects)"
        )
        
        # Submit button
        submitted = st.form_submit_button("💾 Save Profile", use_container_width=True)
        
        if submitted:
            if not name.strip():
                st.error("❌ Please enter your full name.")
            elif not interests_text.strip():
                st.error("❌ Please describe your interests.")
            else:
                student_id = student_id.strip() or str(uuid.uuid4())[:8]
                # Fix extracurriculars parsing
                extracurriculars_list = []
                if extracurriculars.strip():
                    for activity in extracurriculars.split(","):
                        activity_clean = activity.strip()
                        if activity_clean:
                            extracurriculars_list.append({"type": activity_clean, "years": 1})
                
                profile = {
                    "student_id": student_id,
                    "demographics": {
                        "name": name.strip(),
                        "age": int(age),
                        "location": location.strip(),
                        "education_level": education_level
                    },
                    "academic_history": [{
                        "grade": "latest",
                        "year": datetime.datetime.now().year,
                        "subjects": {
                            "math": math,
                            "physics": physics,
                            "chemistry": chemistry,
                            "computer_science": computer_science,
                            "english": english,
                            "biology": biology
                        }
                    }],
                    "interests": {
                        "text_answers": interests_text,
                        "riasec_scores": {
                            "R": realistic,
                            "I": investigative,
                            "A": artistic
                        }
                    },
                    "aptitude_tests": {
                        "logical": logical,
                        "numerical": numerical,
                        "verbal": verbal
                    },
                    "extracurriculars": extracurriculars_list
                }
                
                st.session_state.profile = profile
                saved_id = save_profile_to_db(profile)
                st.success(f"✅ Profile saved successfully! Your Student ID: **{saved_id}**")
                st.info("🎯 Now go to **Get Recommendations** to generate your career suggestions!")

# -----------------------
# Get Recommendations Page
# -----------------------
elif menu == "🚀 Get Recommendations":
    st.title("🚀 Generate Career Recommendations")
    
    # Profile loading section
    st.markdown("### 📥 Load Your Profile")
    
    latest_profile = db.fetch_student_latest()
    
    col1, col2 = st.columns([2, 1])
    with col1:
        student_id_input = st.text_input(
            "Enter Student ID",
            value=latest_profile.get("student_id", "") if latest_profile else "",
            placeholder="Enter your Student ID or leave blank for latest"
        )
    
    with col2:
        use_latest = st.button("🔄 Load Latest Profile", use_container_width=True)
    
    profile_to_use = None
    
    if use_latest and latest_profile:
        profile_to_use = latest_profile
        st.success(f"✅ Loaded latest profile: **{latest_profile.get('name')}**")
    elif student_id_input.strip():
        profile_to_use = db.fetch_student_by_id(student_id_input.strip())
        if profile_to_use:
            st.success(f"✅ Profile loaded: **{profile_to_use.get('name')}**")
        else:
            st.error("❌ Student ID not found. Please check and try again.")
    
    # Display profile preview
    if profile_to_use:
        st.markdown("---")
        st.markdown("### 👤 Profile Preview")
        
        try:
            input_data = json.loads(profile_to_use.get("input_json", "{}"))
            st.json(input_data)
        except Exception as e:
            st.warning(f"Could not parse profile data: {str(e)}")
        
        # Generate recommendations
        if st.button("🎯 Generate Career Recommendations", type="primary", use_container_width=True):
            with st.spinner("🔍 Analyzing your profile and generating personalized recommendations..."):
                try:
                    result = call_reasoner_and_store(input_data)
                    st.session_state.last_result = result
                    st.success("✅ Recommendations generated successfully!")
                except Exception as e:
                    st.error(f"❌ Error generating recommendations: {str(e)}")
    
    # Display recommendations
    if st.session_state.get("last_result"):
        result = st.session_state.last_result
        st.markdown("---")
        st.markdown("## 🎯 Your Career Recommendations")
        
        # Summary
        if result.get("summary_text"):
            st.markdown("### 📊 Summary")
            st.info(result.get("summary_text"))
        
        # Recommendations
        st.markdown("### 💼 Top Career Matches")
        recommendations = result.get("recommendations", [])
        
        if recommendations:
            for i, rec in enumerate(recommendations):
                render_recommendation_card(rec, i)
        else:
            st.warning("No specific recommendations generated. Please try with a more detailed profile.")
        
        # Next Steps
        if result.get("actionable_next_steps"):
            st.markdown("### 🚀 Next Steps")
            for step in result.get("actionable_next_steps", []):
                st.markdown(f"• {step}")
        
        # Download option
        st.markdown("---")
        st.download_button(
            "📥 Download Full Report",
            data=json.dumps(result, indent=2),
            file_name="career_recommendations_report.json",
            mime="application/json",
            use_container_width=True
        )
    else:
        st.info("👆 Load your profile and click 'Generate Career Recommendations' to get started.")

# -----------------------
# History & Feedback Page
# -----------------------
elif menu == "📊 History & Feedback":
    st.title("📊 History & Feedback")
    
    tab1, tab2 = st.tabs(["📋 Profile History", "💬 Feedback"])
    
    with tab1:
        st.markdown("### 📋 Saved Profiles")
        conn = db.get_conn()
        c = conn.cursor()
        c.execute("SELECT id, student_id, name, created_at, output_json FROM students ORDER BY created_at DESC LIMIT 20")
        profiles = c.fetchall()
        conn.close()
        
        if profiles:
            for profile in profiles:
                with st.expander(f"👤 {profile['name']} - {profile['student_id']} ({profile['created_at'][:10]})"):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.markdown(f"**Student ID:** `{profile['student_id']}`")
                        st.markdown(f"**Created:** {profile['created_at']}")
                        st.markdown(f"**Name:** {profile['name']}")
                    
                    with col2:
                        if profile['output_json']:
                            try:
                                output_data = json.loads(profile['output_json'])
                                if output_data.get('recommendations'):
                                    top_rec = output_data['recommendations'][0]
                                    st.download_button(
                                        "📥 Download Report",
                                        data=profile['output_json'],
                                        file_name=f"{profile['student_id']}_report.json",
                                        mime="application/json",
                                        key=f"dl_{profile['id']}"
                                    )
                            except Exception as e:
                                st.write("📝 No recommendations generated")
                        else:
                            st.write("📝 No recommendations generated")
        else:
            st.info("ℹ️ No profiles saved yet. Create your first profile in the 'Create Profile' section!")
    
    with tab2:
        st.markdown("### 💬 User Feedback")
        conn = db.get_conn()
        c = conn.cursor()
        c.execute("SELECT student_id, timestamp, thumbs_up, comment FROM feedback ORDER BY timestamp DESC LIMIT 50")
        feedback_items = c.fetchall()
        conn.close()
        
        if feedback_items:
            for fb in feedback_items:
                sentiment = "👍" if fb['thumbs_up'] else "👎"
                timestamp = fb['timestamp'][:16] if fb['timestamp'] else "Unknown"
                st.markdown(f"**{timestamp}** - `{fb['student_id']}` - {sentiment} - {fb['comment']}")
        else:
            st.info("ℹ️ No feedback submitted yet.")

# -----------------------
# About Page
# -----------------------
elif menu == "ℹ️ About":
    st.title("ℹ️ About AI Career Advisor")
    
    st.markdown("""
    <div style='line-height: 1.6;'>
    ### 🤖 Welcome to AI Career Advisor
    
    **AI Career Advisor** is an intelligent platform designed to help students and young professionals 
    discover their ideal career paths through personalized analysis and AI-powered recommendations.
    
    ---
    
    ### 🎯 Key Features
    
    #### Personalized Career Matching
    - **Smart Analysis**: Evaluate your academic strengths, interests, and aptitudes
    - **Confidence Scoring**: Get recommendations with clear confidence levels
    - **Multiple Career Options**: Explore various suitable career paths
    
    #### Actionable Roadmaps
    - **One-Year Plans**: Detailed quarterly breakdowns of steps to take
    - **Skill Development**: Identify and bridge skill gaps
    - **Practical Guidance**: Concrete actions and learning paths
    
    #### Comprehensive Support
    - **Progress Tracking**: Monitor your career development journey
    - **Feedback System**: Help us improve our recommendations
    - **Export Options**: Download your reports in JSON format
    
    #### Privacy-First Approach
    - **Local Processing**: Your data stays secure and private
    - **Optional Cloud AI**: Choose to enhance with OpenAI integration
    - **Transparent Operations**: Clear how recommendations are generated
    
    ---
    
    ### 🛠 Technologies Used
    
    - **Frontend**: Streamlit - Interactive web application framework
    - **Backend**: Python - Robust data processing and analysis
    - **Storage**: SQLite - Lightweight and efficient data storage
    - **AI Engine**: Custom reasoning system with optional OpenAI integration
    - **Data Format**: JSON - Standardized data exchange format
    
    ---
    
    ### 📈 How It Works
    
    1. **Profile Creation**: You provide your academic, interest, and aptitude data
    2. **Analysis**: Our system processes your unique profile characteristics
    3. **Matching**: Advanced algorithms match you with suitable careers
    4. **Roadmapping**: Detailed plans help you achieve your career goals
    5. **Tracking**: Monitor your progress and update recommendations
    
    ---
    
    ### 🔒 Privacy & Security
    
    We believe your career data is personal and sensitive. That's why:
    - All processing can be done locally on your device
    - No personal data is shared without your explicit permission
    - You maintain full control over your information
    - Transparent data usage policies
    
    ---
    
    ### 🚀 Get Started
    
    Ready to discover your ideal career path? 
    
    **Start by creating your profile in the "Create Profile" section!**
    </div>
    """, unsafe_allow_html=True)
    
    # Center the AI icon
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<h1 style='text-align: center; font-size: 80px;'>🤖</h1>", unsafe_allow_html=True)