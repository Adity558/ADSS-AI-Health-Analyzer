from schemas.report_schema import MedicalReportAnalysis


def build_topics_from_analysis(
    analysis: MedicalReportAnalysis
) -> list[str]:
    """
    Build medical retrieval topics directly from the
    structured medical report analysis.

    This function does not use AI.
    """

    topics = []

    # ==========================================
    # 1. ADSS topics
    # ==========================================

    if analysis.adss:

        if analysis.adss.anxiety:
            topics.append("Anxiety")

        if analysis.adss.depression:
            topics.append("Depression")

        if analysis.adss.stress:
            topics.append("Stress")

    # ==========================================
    # 2. Combine report text for rule matching
    # ==========================================

    report_parts = []

    report_parts.extend(
        analysis.symptoms or []
    )

    report_parts.extend(
        analysis.findings or []
    )

    report_parts.extend(
        analysis.doctor_advice or []
    )

    report_parts.extend(
        analysis.other_issues or []
    )

    report_text = " ".join(
        report_parts
    ).lower()

    # ==========================================
    # 3. Sleep-related topic
    # ==========================================

    sleep_keywords = [
        "sleep",
        "insomnia",
        "difficulty falling asleep"
    ]

    if any(
        keyword in report_text
        for keyword in sleep_keywords
    ):
        topics.append(
            "Sleep difficulties"
        )

    # ==========================================
    # 4. Concentration-related topic
    # ==========================================

    concentration_keywords = [
        "concentration",
        "concentrating",
        "focus",
        "attention"
    ]

    if any(
        keyword in report_text
        for keyword in concentration_keywords
    ):
        topics.append(
            "Concentration difficulties"
        )

    # ==========================================
    # 5. Counseling-related topic
    # ==========================================

    counseling_keywords = [
        "counseling",
        "counselling",
        "therapy"
    ]

    if any(
        keyword in report_text
        for keyword in counseling_keywords
    ):
        topics.append(
            "Counseling"
        )

    # ==========================================
    # 6. Academic-related topic
    # ==========================================

    academic_keywords = [
        "academic",
        "examination",
        "exam",
        "student",
        "study"
    ]

    if any(
        keyword in report_text
        for keyword in academic_keywords
    ):
        topics.append(
            "Academic stress"
        )

    # ==========================================
    # 7. Remove duplicate topics
    # ==========================================

    unique_topics = []

    for topic in topics:

        if topic not in unique_topics:
            unique_topics.append(
                topic
            )

    return unique_topics