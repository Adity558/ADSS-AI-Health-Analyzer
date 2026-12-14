"""
Local translation engine using Ollama + Gemma 3.

English -> Hindi
"""

import requests


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "gemma3:4b"


def translate_text(text: str) -> str:
    """
    Translate English text into Hindi using
    the locally running Gemma 3 model.
    """

    if not text or not text.strip():
        return text

    prompt = f"""
You are a professional medical translator.

Translate the following English medical text into Hindi.

Rules:
- Preserve the exact medical meaning.
- Do not add information.
- Do not remove information.
- Do not explain anything.
- Return ONLY the Hindi translation.
- Preserve numbers, measurements, dates, and medical terms where appropriate.

English text:

{text}
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1
            }
        },
        timeout=120
    )

    response.raise_for_status()

    data = response.json()

    translated_text = data.get("response", "").strip()

    if not translated_text:
        raise ValueError(
            "Gemma returned an empty translation."
        )

    return translated_text
    