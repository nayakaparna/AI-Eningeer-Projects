def run_report_agent(state):
    report = {
        "course_name": state["course_name"],
        "caller_name": state.get("caller_name"),
        "student_name": state.get("student_name"),
        "detected_language": state.get("detected_language"),
        "student_analysis": state.get("student_analysis", {}),
        "caller_analysis": state.get("caller_analysis", {}),
        "objection_analysis": state.get("objection_analysis", {}),
        "conversion_analysis": state.get("conversion_analysis", {}),
        "transcript_note": "Review the transcript and audio before making high-impact decisions."
    }
    return {"final_report": report}
