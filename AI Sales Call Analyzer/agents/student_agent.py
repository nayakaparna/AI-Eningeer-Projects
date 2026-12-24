from agents.common import call_ollama_json, transcript_for_prompt

SYSTEM = """
You are the Student Needs Analysis Agent for an education and training business.
Use only evidence in the transcript. Do not invent student details or assume interest.
Return valid JSON with these keys:
student_profile (string), current_skill_level (string), learning_goal (string),
course_interest (string), budget_or_fee_concern (string), preferred_timing (string),
decision_timeline (string), intent (Hot|Warm|Cold|Unclear),
positive_signals (array of strings), concerns (array of strings),
evidence_quotes (array of short exact transcript excerpts), missing_information (array).
If information is absent, say "Not mentioned". Be fair and avoid demographic assumptions.
"""

def run_student_agent(state):
    prompt = f"""
Course discussed: {state['course_name']}
Student label: {state.get('student_name') or 'Not provided'}

CALL TRANSCRIPT:
{transcript_for_prompt(state['transcript'])}
"""
    return {"student_analysis": call_ollama_json(SYSTEM, prompt)}
