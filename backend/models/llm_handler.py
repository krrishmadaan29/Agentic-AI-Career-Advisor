# backend/models/llm_handler.py
import os
import json
from typing import Dict, Any

# If OpenAI is available and you set LLM_MODE=openai and OPENAI_API_KEY env var,
# this module will use OpenAI's ChatCompletion. Otherwise it falls back to the deterministic reasoner.
LLM_MODE = os.getenv("LLM_MODE", "deterministic")  # 'deterministic' or 'openai'
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", None)
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

def ask_llm_using_openai(system_prompt: str, user_prompt: str) -> str:
    try:
        import openai
    except Exception as e:
        raise RuntimeError("openai package not installed. Install 'openai' or set LLM_MODE=deterministic") from e
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY env var not set.")
    openai.api_key = OPENAI_API_KEY
    resp = openai.ChatCompletion.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.2,
        max_tokens=1200
    )
    return resp["choices"][0]["message"]["content"]

def ask(profile: Dict[str, Any]) -> Dict[str, Any]:
    """
    Returns a recommendation dict (same schema as reasoner.recommend).
    If LLM_MODE=openai and keys set, uses OpenAI. Otherwise calls local deterministic reasoner.
    """
    if LLM_MODE == "openai":
        system_prompt = ""
        spath = os.path.join(os.path.dirname(__file__), "..", "prompts", "system_prompt.txt")
        try:
            with open(spath, "r", encoding="utf-8") as f:
                system_prompt = f.read()
        except Exception:
            system_prompt = "You are CareerGPT. Return JSON only."
        # build user prompt with profile embedded
        user_prompt = "Student profile JSON:\n" + json.dumps(profile, indent=2) + "\n\nReturn JSON per schema."
        raw = ask_llm_using_openai(system_prompt, user_prompt)
        # Try parsing JSON from raw output (best-effort)
        import re
        idx = raw.find("{")
        if idx != -1:
            try:
                candidate = raw[idx:]
                return json.loads(candidate)
            except Exception:
                # fallback: return raw_text under summary_text
                return {"recommendations": [], "summary_text": raw, "actionable_next_steps": [], "assessment_to_validate": [], "missing_info": []}
        else:
            return {"recommendations": [], "summary_text": raw, "actionable_next_steps": [], "assessment_to_validate": [], "missing_info": []}
    else:
        # deterministic fallback
        from ..reasoner import recommend as deterministic_recommend
        return deterministic_recommend(profile)
