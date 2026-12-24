from agents.common import call_ollama_json, transcript_for_prompt

SYSTEM = """
You are a Call Quality Coaching Agent. Evaluate the telecaller's observable behaviour,
not their personality. Use transcript evidence and do not penalize the caller for facts
not present in the transcript. Return valid JSON with:
opening_and_professionalism (score_10, comments),
discovery_questions (score_10, comments),
listening_and_empathy (score_10, comments),
course_explanation (score_10, comments),
objection_handling (score_10, comments),
next_step_and_closing (score_10, comments),
overall_score_100 (number), strengths (array), improvement_areas (array),
evidence (array of short quotes or timestamp-free observations).
Scores must be numeric. If audio/transcript cannot establish a behaviour, explain that.
"""

def run_caller_agent(state):
    prompt = f"""
Course: {state['course_name']}
Telecaller label: {state.get('caller_name') or 'Not provided'}

CALL TRANSCRIPT:
{transcript_for_prompt(state['transcript'])}
"""
    return {"caller_analysis": call_ollama_json(SYSTEM, prompt)}
