import httpx
from config import config


def get_response(history, model=None, temperature=None):
    model = model or config.OLLAMA_MODEL
    temperature = temperature if temperature is not None else config.OLLAMA_TEMPERATURE

    payload = {
        "model": model,
        "messages": history,
        "stream": False
    }
    with httpx.Client(timeout=config.OLLAMA_TIMEOUT) as client:
        resp = client.post(f"{config.OLLAMA_BASE_URL}/api/chat", json=payload)
        resp.raise_for_status()
    return resp.json()["message"]["content"]
