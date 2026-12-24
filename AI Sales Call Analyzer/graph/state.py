from typing import TypedDict, Any, Optional

class SalesCallState(TypedDict, total=False):
    audio_file: str
    course_name: str
    caller_name: Optional[str]
    student_name: Optional[str]
    detected_language: str
    transcript: str
    student_analysis: dict[str, Any]
    caller_analysis: dict[str, Any]
    objection_analysis: dict[str, Any]
    conversion_analysis: dict[str, Any]
    final_report: dict[str, Any]
