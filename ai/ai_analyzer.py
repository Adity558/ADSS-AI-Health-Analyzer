import json

from ai.ai_client import client

from schemas.report_schema import MedicalReportAnalysis
from schemas.ai_analysis_schema import AIAnalysisResult
from ai.prompts import SYSTEM_PROMPT


def analyze_report_with_ai(
    report: MedicalReportAnalysis
) -> AIAnalysisResult:

    # Convert structured medical report into JSON
    report_json = report.model_dump_json(
        indent=2
    )

    # Send report to Groq
    response = client.chat.completions.create(
        # model="llama-3.3-70b-versatile",
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": (
                    "Analyze the following structured "
                    "medical report:\n\n"
                    f"{report_json}"
                )
            }
        ],

        temperature=0.7,

        response_format={
            "type": "json_object"
        }
    )

    # Get AI response
    content = response.choices[0].message.content

    if not content:
        raise ValueError(
            "Groq returned an empty AI response."
        )

    # Convert JSON string into Python dictionary
    ai_data = json.loads(content)

    # Validate AI output using Pydantic
    return AIAnalysisResult(**ai_data)