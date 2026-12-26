import json
import re
import requests
from config import OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT, MAX_TRANSCRIPT_CHARS

def transcript_for_prompt(transcript):
    if len(transcript) <= MAX_TRANSCRIPT_CHARS:
        return transcript
    return transcript[:MAX_TRANSCRIPT_CHARS] + (
        "\n[Transcript shortened for this analysis. Review the full transcript separately.]"
    )

def call_ollama_json(system_prompt, user_prompt):
    response = requests.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json={
            "model": OLLAMA_MODEL,
            "stream": False,
            "format": "json",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "options": {"temperature": 0.2}
        },
        timeout=OLLAMA_TIMEOUT
    )
    response.raise_for_status()
    content = response.json()["message"]["content"].strip()

    # Be tolerant if a model wraps JSON in Markdown fences.
    content = re.sub(r"^```(?:json)?\s*|\s*```$", "", content, flags=re.I)
    try:
        return json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError(
            "Ollama did not return valid JSON. Try a stronger model or inspect its response: "
            + content[:1000]
        ) from exc
