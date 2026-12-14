"""
IndicTrans2 Translator
English → Hindi
"""

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

MODEL_NAME = "ai4bharat/indictrans2-en-indic-1B"

print("Loading IndicTrans2 model...")

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_NAME,
    trust_remote_code=True
)

model = AutoModelForSeq2SeqLM.from_pretrained(
    MODEL_NAME,
    trust_remote_code=True
)

print("IndicTrans2 loaded successfully.")


def translate_text(
    text: str
) -> str:
    """
    Translate English text to Hindi.
    """

    if not text.strip():
        return text

    inputs = tokenizer(
        text,
        return_tensors="pt"
    )

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=512
        )

    translated = tokenizer.decode(
        outputs[0],
        skip_special_tokens=True
    )

    return translated