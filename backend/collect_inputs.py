# backend/collect_inputs.py
import uuid
import json
import argparse
from backend import db

def collect_via_cli():
    print("=== Collect Student Input ===")
    name = input("Name: ").strip() or "Unknown"
    age = int(input("Age: ").strip() or 17)
    student_id = input("Student ID (leave blank to auto-generate): ").strip() or str(uuid.uuid4())
    print("\nEnter latest academic subjects (enter blank to skip). Use numeric scores 0-100.")
    subjects = {}
    while True:
        k = input("Subject name (or press enter to finish): ").strip()
        if not k:
            break
        v = input(f"Score for {k}: ").strip()
        try:
            v = float(v)
        except:
            v = 0.0
        subjects[k] = v
    interests_text = input("Short: What do you like? (one line): ").strip()
    riasec = {}
    if input("Do you want to input RIASEC scores? (y/n): ").strip().lower() == "y":
        for r in ["R","I","A","S","E","C"]:
            v = input(f"{r} (0-10): ").strip()
            riasec[r] = float(v) if v else 0.0

    aptitudes = {}
    if input("Input any aptitudes? (logical/numerical/verbal) (y/n): ").strip().lower() == "y":
        for a in ["logical","numerical","verbal","spatial"]:
            v = input(f"{a} (0-100): ").strip()
            aptitudes[a] = float(v) if v else 0.0

    ecs = []
    if input("Any extracurriculars to add? (y/n): ").strip().lower() == "y":
        while True:
            t = input("Type (e.g., robotics_club) or blank to finish: ").strip()
            if not t: break
            years = input("Years (optional): ").strip()
            ecs.append({"type": t, "years": float(years) if years else 0})

    profile = {
        "student_id": student_id,
        "demographics": {"name": name, "age": age},
        "academic_history": [{"grade": "latest", "year": None, "subjects": subjects}],
        "interests": {"text_answers": interests_text, "riasec_scores": riasec},
        "aptitude_tests": aptitudes,
        "extracurriculars": ecs
    }
    db.init_db()
    db.save_student_input(student_id, name, age, profile)
    print(f"Saved profile for student_id={student_id}")
    print(json.dumps(profile, indent=2))

if __name__ == "__main__":
    collect_via_cli()
