def build_medical_queries(
    topics: list[str]
) -> list[str]:
    """
    Build focused PubMed search queries
    from medical retrieval topics.

    The queries are designed for the
    psychological / mental-health context
    of the report.
    """

    queries = []

    for topic in topics:

        cleaned_topic = topic.strip()

        if not cleaned_topic:
            continue

        topic_lower = cleaned_topic.lower()

        # ==========================================
        # Anxiety
        # ==========================================

        if topic_lower == "anxiety":

            query = (
                "anxiety AND "
                "(psychological OR mental health) AND "
                "(students OR young adults)"
            )

        # ==========================================
        # Depression
        # ==========================================

        elif topic_lower == "depression":

            query = (
                "depression AND "
                "(psychological OR mental health) AND "
                "(students OR young adults)"
            )

        # ==========================================
        # Stress
        # ==========================================

        elif topic_lower == "stress":

            query = (
                "psychological stress AND "
                "(anxiety OR depression OR sleep) AND "
                "(students OR young adults)"
            )

        # ==========================================
        # Sleep difficulties
        # ==========================================

        elif topic_lower == "sleep difficulties":

            query = (
                "(sleep difficulties OR insomnia OR poor sleep) AND "
                "(anxiety OR depression OR psychological stress) AND "
                "(students OR young adults)"
            )

        # ==========================================
        # Concentration difficulties
        # ==========================================

        elif topic_lower == "concentration difficulties":

            query = (
                "(concentration OR attention OR cognitive performance "
                "OR cognitive functioning) AND "
                "(anxiety OR depression OR psychological stress) AND "
                "(students OR university OR college)"
            )

        # ==========================================
        # Counseling
        # ==========================================

        elif topic_lower in {
            "counseling",
            "counselling"
        }:

            query = (
                "(psychological counseling OR psychotherapy) AND "
                "(anxiety OR depression OR psychological stress) AND "
                "(students OR young adults)"
            )

        # ==========================================
        # Academic stress
        # ==========================================

        elif topic_lower == "academic stress":

            query = (
                "(academic stress OR academic pressure "
                "OR academic workload OR examination stress) AND "
                "(students OR university OR college)"
            )

        # ==========================================
        # Fallback for unknown topics
        # ==========================================

        else:

            query = (
                f"{cleaned_topic} AND "
                "(psychological OR mental health)"
            )

        queries.append(
            query
        )

    return queries