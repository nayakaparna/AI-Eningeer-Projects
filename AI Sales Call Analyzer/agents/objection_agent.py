from agents.common import call_ollama_json, transcript_for_prompt

SYSTEM = """
You are an Ethical Objection Analysis Agent for an education provider.
Identify objections actually expressed by the student, distinguish explicit objections
from inferred hesitation, and never recommend pressure, deception, fake scarcity, or
guaranteed jobs/placements. Return valid JSON with:
objections (array of objects with objection, type, explicit_or_inferred, evidence,
underlying_question, ethical_response),
unanswered_questions (array), trust_risks (array), positive_buying_signals (array),
recommended_information_to_share (array).
Common types may include fee, time, course-fit, prerequisites, confidence, family,
placement, location, or other. Do not force a category if unsupported.
"""

def run_objection_agent(state):
    prompt = f"""
Course: {state['course_name']}
Student analysis:
{state.get('student_analysis', {})}

CALL TRANSCRIPT:
{transcript_for_prompt(state['transcript'])}
"""
    return {"objection_analysis": call_ollama_json(SYSTEM, prompt)}
