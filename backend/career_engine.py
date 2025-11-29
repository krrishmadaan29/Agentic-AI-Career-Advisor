# backend/career_engine.py
import json
from backend import db
from backend.models import llm_handler

def run_for_latest():
    db.init_db()
    row = db.fetch_student_latest()
    if not row:
        print("No student found. Run collect_inputs.py first.")
        return
    student_id = row["student_id"]
    input_json = json.loads(row["input_json"])
    # call adapter (which will use deterministic reasoner if LLM_MODE != openai)
    result = llm_handler.ask(input_json)
    # Save structured JSON as output
    db.save_student_output(student_id, result)
    print("=== Recommendation saved for student_id:", student_id)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    run_for_latest()
