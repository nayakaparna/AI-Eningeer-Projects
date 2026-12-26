import json
from database.db import get_connection

def save_call(audio_file, course_name, caller_name, student_name,
              detected_language, transcript, analysis):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO calls
        (audio_file, course_name, caller_name, student_name,
         detected_language, transcript, analysis_json)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        audio_file, course_name, caller_name, student_name,
        detected_language, transcript,
        json.dumps(analysis, ensure_ascii=False)
    ))
    call_id = cursor.lastrowid
    conn.commit()
    cursor.close()
    conn.close()
    return call_id
