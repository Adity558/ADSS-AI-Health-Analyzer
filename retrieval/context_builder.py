from schemas.report_schema import MedicalReportAnalysis


def build_report_context(
    report: MedicalReportAnalysis
) -> str:
    """
    Build retrieval context from the structured
    medical report.

    Only documented report information is used.
    """

    context_parts = []

    # Symptoms
    context_parts.extend(
        report.symptoms
    )

    # Clinical findings
    context_parts.extend(
        report.findings
    )

    # Doctor advice
    context_parts.extend(
        report.doctor_advice
    )

    # Other documented issues
    context_parts.extend(
        report.other_issues
    )

    # Follow-up
    if report.follow_up:
        context_parts.append(
            report.follow_up
        )

    # Remove empty values
    context_parts = [
        item.strip()
        for item in context_parts
        if item and item.strip()
    ]

    return " ".join(
        context_parts
    )