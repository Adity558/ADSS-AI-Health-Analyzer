"""
Medical Report Translation Pipeline

Uses:
    - Medical dictionary for fixed terminology
    - Ollama + Gemma 3 for normal text
    - Recursive processing for nested JSON

Supported:
    English -> Hindi
"""

from typing import Any
from urllib.parse import urlparse

from translation.translation_engine import translate_text
from translation.medical_dictionary import MEDICAL_DICTIONARY


# ============================================================
# Public Function
# ============================================================

def translate_report(
    report: dict[str, Any],
    language: str = "Hindi"
) -> dict[str, Any]:
    """
    Translate a complete medical report.

    JSON keys remain unchanged.

    Example:

        {
            "status": "success",
            "analysis": {
                "symptoms": [
                    "Difficulty concentrating"
                ]
            }
        }

    becomes:

        {
            "status": "सफल",
            "analysis": {
                "symptoms": [
                    "ध्यान केंद्रित करने में कठिनाई"
                ]
            }
        }
    """

    # --------------------------------------------------------
    # English does not require translation
    # --------------------------------------------------------

    if language.lower() == "english":
        return report

    # --------------------------------------------------------
    # Currently Hindi is supported
    # --------------------------------------------------------

    if language.lower() != "hindi":
        raise ValueError(
            "Only English and Hindi are currently supported."
        )

    print("========================================")
    print("STARTING MEDICAL REPORT TRANSLATION")
    print("Language: Hindi")
    print("========================================")

    translated_report = _translate_value(report)

    print("========================================")
    print("TRANSLATION COMPLETED")
    print("========================================")

    return translated_report


# ============================================================
# Recursive Value Translator
# ============================================================

def _translate_value(value: Any) -> Any:

    # ========================================================
    # Dictionary
    # ========================================================

    if isinstance(value, dict):

        translated = {}

        for key, item in value.items():

            # IMPORTANT:
            # Never translate JSON keys.
            translated[key] = _translate_value(item)

        return translated

    # ========================================================
    # List
    # ========================================================

    if isinstance(value, list):

        return [
            _translate_value(item)
            for item in value
        ]

    # ========================================================
    # String
    # ========================================================

    if isinstance(value, str):

        return _translate_string(value)

    # ========================================================
    # Numbers / Boolean / None
    # ========================================================

    return value


# ============================================================
# String Translator
# ============================================================

def _translate_string(text: str) -> str:

    text = text.strip()

    # --------------------------------------------------------
    # Empty string
    # --------------------------------------------------------

    if not text:
        return text

    # --------------------------------------------------------
    # URL
    # --------------------------------------------------------

    if _is_url(text):

        print("SKIP URL:", text)

        return text

    # --------------------------------------------------------
    # Check medical dictionary
    # --------------------------------------------------------

    dictionary_translation = (
        MEDICAL_DICTIONARY.get(
            text.lower()
        )
    )

    if dictionary_translation:

        print(
            "DICTIONARY:",
            repr(text),
            "->",
            repr(dictionary_translation)
        )

        return dictionary_translation

    # --------------------------------------------------------
    # Translate using Gemma
    # --------------------------------------------------------

    print(
        "GEMMA TRANSLATING:",
        repr(text)
    )

    translated = translate_text(text)

    print(
        "GEMMA RESULT:",
        repr(translated)
    )

    return translated


# ============================================================
# URL Detection
# ============================================================

def _is_url(text: str) -> bool:

    try:

        parsed = urlparse(text)

        return parsed.scheme in {
            "http",
            "https"
        } and bool(parsed.netloc)

    except Exception:

        return False