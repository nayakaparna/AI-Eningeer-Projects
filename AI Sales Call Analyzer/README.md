# AI Sales Call Analyzer - LangGraph Multi-Agent (CLI)

This is a Python command-line project. It has no React, Spring Boot, FastAPI or Streamlit frontend.

## What it does

1. Reads a recorded telecaller audio file.
2. Transcribes speech with Faster-Whisper (language auto-detection).
3. Runs five LangGraph nodes:
   - Student Needs Agent
   - Caller Quality Agent
   - Objection Analysis Agent
   - Ethical Follow-up Strategy Agent
   - Final Report Agent
4. Uses Ollama for local LLM inference (default: `qwen3:1.7b`).
5. Saves a JSON report and attempts to store the transcript and analysis in MySQL.

The agents are specialized LLM-powered Python nodes coordinated by LangGraph. The graph is sequential in this first version so it is easy to learn and debug.

## Requirements

- Windows 10/11
- Python 3.10+ (Python 3.11 recommended)
- MySQL Server
- Ollama
- A supported audio file (for example WAV, MP3, M4A; actual codec support depends on your FFmpeg installation)

## Setup in PowerShell

```powershell
py -3.12 -m venv venv
.\venv312\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and enter your MySQL password. Keep MySQL running.

Install and start Ollama, then download the model:

```powershell
ollama pull 3:1.7b
ollama run 3:1.7b
```

You can exit the interactive Ollama prompt after confirming it works; the Ollama service should remain available.

Run the program from the project root:

```powershell
python main.py
```

Enter the full audio path. Example:

```text
D:\calls\student_call_01.mp3
```

## MySQL

The program creates the configured database and `calls` table automatically after analysis. It connects first to MySQL using the host/user/password in `.env`; that MySQL user must have permission to create a database. If your user cannot create databases, create it manually:

```sql
CREATE DATABASE sales_call_analyzer;
```

Then run the program again.

View saved calls:

```sql
USE sales_call_analyzer;
SELECT id, course_name, caller_name, student_name, detected_language, created_at
FROM calls
ORDER BY id DESC;
```

## How LangGraph works here

`graph/state.py` defines the shared state. Each node receives the current state and returns only the fields it adds.

`graph/sales_graph.py` defines the flow:

```text
START
  -> student_analysis
  -> caller_analysis
  -> objection_analysis
  -> conversion_strategy
  -> final_report
  -> END
```

For example, the student agent writes `student_analysis` into state. The caller agent then reads the same transcript and adds `caller_analysis`. The objection agent can use the student analysis too. The conversion agent reads all earlier analyses to create a follow-up plan.

## Important limitations

- First run downloads the Whisper model; this can take time.
- CPU transcription may be slow. `small` is a practical starting model; try `medium` for better accuracy if your machine can handle it.
- Tamil-English code switching, accents, low volume and background noise can reduce transcription accuracy. Always review the transcript before trusting the analysis.
- This version does not identify which speaker is the telecaller automatically. The analysis evaluates the whole transcript; for speaker-specific scoring, add diarization and manually map speaker labels to caller/student.
- Long transcripts are shortened to `MAX_TRANSCRIPT_CHARS` for each LLM prompt. Increase this setting carefully if your Ollama model has enough context.
- AI scores are coaching suggestions, not definitive employee-performance ratings. Review the audio and context before acting.
- Obtain appropriate consent before recording and analysing calls. Restrict access to recordings and reports, and define a retention/deletion policy.
- Do not use false placement claims, fake urgency, or pressure tactics. Recommendations should help the student make an informed decision.

## Troubleshooting

**Ollama connection error:** make sure Ollama is running and `http://localhost:11434` is reachable.

**Model not found:** run `ollama pull qwen3:4b` and verify `OLLAMA_MODEL` in `.env`.

**Whisper / FFmpeg error:** install FFmpeg and ensure it is on Windows PATH, then reopen PowerShell.

**MySQL access denied:** check `MYSQL_USER`, `MYSQL_PASSWORD`, host and database permissions in `.env`.

**Invalid JSON from model:** retry, use a model with stronger instruction following, or increase model/context capacity. The code requests JSON mode from Ollama.
