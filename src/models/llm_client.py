"""Asks the AI model that runs on this device (Ollama)."""
import httpx

URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen3.5:4b"
TIME_LIMIT = 60  # seconds


class LLMError(Exception):
    """Ollama is off, too slow or does not have the model."""


def ask_llm(instructions, text):
    body = {
        "model": MODEL,
        "messages": [{"role": "system", "content": instructions}, {"role": "user", "content": text}],
        "stream": False,
        "think": False,  # much faster
        "options": {"temperature": 0.1, "num_predict": 150, "num_ctx": 4096},
    }
    try:
        response = httpx.post(URL, json=body, timeout=TIME_LIMIT)
        response.raise_for_status()
        return response.json()["message"]["content"].strip()
    except (httpx.HTTPError, ValueError, KeyError) as error:
        raise LLMError(f"{MODEL} did not answer ({error!r})") from error
