import json
from pathlib import Path
from datetime import datetime

def save_report(report):
    output_dir = Path("reports/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"sales_call_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    path = output_dir / filename
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return path

def print_report(report):
    print("\n========== SALES CALL ANALYSIS ==========")
    print("Course:", report.get("course_name"))
    print("Student:", report.get("student_name") or "Not provided")
    print("Caller:", report.get("caller_name") or "Not provided")

    student = report.get("student_analysis", {})
    caller = report.get("caller_analysis", {})
    objections = report.get("objection_analysis", {})
    conversion = report.get("conversion_analysis", {})

    print("\n--- STUDENT ---")
    print("Intent:", student.get("intent", "Not available"))
    print("Goal:", student.get("learning_goal", "Not mentioned"))
    print("Concerns:", student.get("concerns", []))

    print("\n--- CALLER COACHING ---")
    print("Overall score:", caller.get("overall_score_100", "Not available"), "/ 100")
    print("Strengths:", caller.get("strengths", []))
    print("Improvement areas:", caller.get("improvement_areas", []))

    print("\n--- OBJECTIONS ---")
    for item in objections.get("objections", []):
        print("-", item.get("objection"), "| Ethical response:", item.get("ethical_response"))

    print("\n--- FOLLOW-UP PLAN ---")
    print("Priority:", conversion.get("lead_priority", "Not available"))
    print("Next action:", conversion.get("recommended_next_action", "Not available"))
    print("Timing:", conversion.get("follow_up_timing", "Not available"))
    print("Call opening:", conversion.get("sample_call_opening", "Not available"))
    print("WhatsApp:", conversion.get("whatsapp_follow_up", "Not available"))
