from agents.common import call_ollama_json

SYSTEM = """
You are an Ethical Follow-up Strategy Agent for an education business.
Recommend helpful next steps based on evidence, not manipulation. Do not promise jobs,
salary, placement, certificates, discounts, or outcomes unless confirmed in the input.
Return valid JSON with:
lead_priority (High|Medium|Low|Needs review),
priority_reason (string),
recommended_next_action (string),
follow_up_timing (string),
next_call_plan (array of steps),
suggested_questions (array),
sample_call_opening (string),
whatsapp_follow_up (string),
conversion_blockers (array),
what_not_to_claim (array).
Make the message respectful and give the student freedom to decline.
"""

def run_conversion_agent(state):
    prompt = f"""
Course: {state['course_name']}
Student analysis: {state.get('student_analysis', {})}
Caller quality analysis: {state.get('caller_analysis', {})}
Objection analysis: {state.get('objection_analysis', {})}

Create a practical next-step plan. Do not infer that the student will enroll.
"""
    return {"conversion_analysis": call_ollama_json(SYSTEM, prompt)}
