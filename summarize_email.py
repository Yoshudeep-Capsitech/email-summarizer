import sys
import email
from email import policy
from email.parser import BytesParser
import requests
import os

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:0.6b") 
# Pull the model
try:
    response = requests.post(f"{OLLAMA_HOST}/api/pull", json={"name": OLLAMA_MODEL})
    if response.status_code == 200:
        print(f"Model '{OLLAMA_MODEL}' pulled successfully.")
    else:
        print(f"Failed to pull model '{OLLAMA_MODEL}': {response.text}")
except Exception as e:
    print(f"Warning: Could not pull model '{OLLAMA_MODEL}': {e}")


def extract_email_text(file_path):
    if file_path.endswith('.eml'):
        with open(file_path, 'rb') as f:
            msg = BytesParser(policy=policy.default).parse(f)
            subject = msg['subject'] or "No Subject"
            body = msg.get_body(preferencelist=('plain'))
            content = body.get_content() if body else "No Content"
            return f"Subject: {subject}\n\n{content}"
    elif file_path.endswith('.txt'):
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    else:
        return "Unsupported file format."


def summarize_with_llama(text):
    response = requests.post(
        f"{OLLAMA_HOST}/api/generate",
        json={
            "model": OLLAMA_MODEL,
            "prompt": f"Summarize this email:\n\n{text}\n\nSummary: /no_think",
            "stream": False
        }
    )
    if response.status_code == 200:
        return response.json().get("response", "").strip()
    else:
        return f"Error from Ollama: {response.text}"
