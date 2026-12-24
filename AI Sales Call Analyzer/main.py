from pathlib import Path
from transcription.transcriber import transcribe_audio
from database.db import initialize_database
from database.repository import save_call
from graph.sales_graph import build_sales_graph
from reports.report_generator import save_report, print_report

def ask_optional(label):
    value = input(f"{label} (press Enter to skip): ").strip()
    return value or None

def main():
    print("\n===== AI SALES CALL ANALYZER - LANGGRAPH MULTI-AGENT =====")
    audio_file = input("Enter audio file path: ").strip().strip('"')
    if not Path(audio_file).is_file():
        print("Audio file not found. Check the path and try again.")
        return

    course_name = input("Course name: ").strip() or "Not specified"
    caller_name = ask_optional("Telecaller name")
    student_name = ask_optional("Student name")

    print("\n1. Transcribing audio...")
    transcript, language = transcribe_audio(audio_file)
    if not transcript.strip():
        print("No speech was detected. Check the audio file.")
        return

    print(f"Detected language: {language}")
    print("\nTranscript preview:")
    print(transcript[:1500])
    print("\nPlease verify the transcript, especially names, fees, dates and course details.")
    proceed = input("Continue with AI analysis? (yes/no): ").strip().lower()
    if proceed != "yes":
        print("Analysis cancelled.")
        return

    print("\n2. Running LangGraph analysis agents...")
    graph = build_sales_graph()
    initial_state = {
        "audio_file": audio_file,
        "course_name": course_name,
        "caller_name": caller_name,
        "student_name": student_name,
        "detected_language": language,
        "transcript": transcript
    }
    result = graph.invoke(initial_state)
    report = result["final_report"]

    print("\n3. Saving report...")
    report_path = save_report(report)
    try:
        initialize_database()
        call_id = save_call(
            audio_file, course_name, caller_name, student_name,
            language, transcript, report
        )
        print(f"Saved in MySQL. Call ID: {call_id}")
    except Exception as exc:
        print("MySQL save failed:", exc)
        print("The JSON report is still saved locally.")

    print_report(report)
    print(f"\nJSON report saved at: {report_path}")

if __name__ == "__main__":
    main()
