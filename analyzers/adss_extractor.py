import re

from schemas.report_schema import (
    ADSSResult,
    ADSSAnalysis,
)


def extract_condition(
    text: str,
    condition: str
) -> ADSSResult:

    score = None
    severity = None

    # --------------------------------
    # Find condition score
    # --------------------------------

    score_pattern = (
        rf"{condition}\s*[:\-]?\s*"
        rf"(\d+(?:\.\d+)?)"
    )

    score_match = re.search(
        score_pattern,
        text,
        re.IGNORECASE
    )

    if score_match:
        score = float(
            score_match.group(1)
        )

    # --------------------------------
    # Find condition severity
    # --------------------------------

    severity_pattern = (
        rf"{condition}.*?"
        rf"(normal|low|mild|moderate|high|severe)"
    )

    severity_match = re.search(
        severity_pattern,
        text,
        re.IGNORECASE | re.DOTALL
    )

    if severity_match:
        severity = (
            severity_match
            .group(1)
            .title()
        )

    # --------------------------------
    # Return result
    # --------------------------------

    return ADSSResult(
        score=score,
        severity=severity,
        source="reported"
    )


def extract_adss(text: str) -> ADSSAnalysis:

    anxiety = extract_condition(
        text,
        "anxiety"
    )

    depression = extract_condition(
        text,
        "depression"
    )

    stress = extract_condition(
        text,
        "stress"
    )

    return ADSSAnalysis(
        anxiety=anxiety,
        depression=depression,
        stress=stress
    )