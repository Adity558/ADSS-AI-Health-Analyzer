import re

from schemas.retrieval_schema import MedicalEvidence


# ==========================================
# Generic words to ignore
# ==========================================

STOP_WORDS = {
    "management",
    "review",
    "techniques",
    "clinical",
    "guidance",
    "evidence",
    "based",
    "health",
    "medical",
    "the",
    "and",
    "are",
    "is",
    "of",
    "to",
    "in",
    "with",
    "for",
    "after",
    "continue",
    "maintain",
    "reported",
    "present"
}


# ==========================================
# Mental-health domain terms
# ==========================================

MENTAL_HEALTH_TERMS = {
    "anxiety",
    "depression",
    "depressive",
    "stress",
    "psychological",
    "psychology",
    "psychiatric",
    "mental",
    "wellbeing",
    "wellness",
    "counseling",
    "counselling",
    "therapy",
    "psychotherapy",
    "sleep",
    "insomnia",
    "mood",
    "emotional",
    "behavioral",
    "behavioural",
    "student",
    "students",
    "academic",
    "university",
    "college"
}


# ==========================================
# Student / academic population terms
# ==========================================

STUDENT_POPULATION_TERMS = {
    "student",
    "students",
    "college",
    "university",
    "undergraduate",
    "undergraduates",
    "academic",
    "campus"
}


# ==========================================
# Topic-specific concepts
# ==========================================

TOPIC_CONCEPTS = {

    "anxiety": {
        "anxiety",
        "anxious"
    },

    "depression": {
        "depression",
        "depressive"
    },

    "stress": {
        "psychological stress",
        "perceived stress",
        "emotional stress",
        "academic stress",
        "student stress",
        "stress symptoms",
        "stress levels"
    },

    "sleep difficulties": {
        "sleep difficulties",
        "difficulty sleeping",
        "poor sleep",
        "sleep problems",
        "sleep disturbance",
        "sleep disturbances",
        "disturbed sleep",
        "sleep quality",
        "poor sleep quality",
        "insomnia"
    },

    "concentration difficulties": {
        "concentration difficulties",
        "difficulty concentrating",
        "difficulty with concentration",
        "concentration problems",
        "poor concentration",
        "impaired concentration",
        "attention problems",
        "attention difficulties",
        "difficulty paying attention",
        "attention impairment",

        # Broader supporting cognitive concepts
        "cognitive difficulties",
        "cognitive functioning",
        "cognitive performance"
    },

    "counseling": {
        "psychological counseling",
        "psychological counselling",
        "mental health counseling",
        "mental health counselling",
        "psychotherapy",
        "psychological intervention",
        "psychological interventions",
        "cognitive behavioral therapy",
        "cognitive behavioural therapy"
    },

    "academic stress": {
        "academic stress",
        "academic pressure",
        "academic workload",
        "examination stress",
        "exam stress",
        "student stress",
        "educational stress",
        "study stress",
        "academic demands",
        "academic performance"
    }
}


# ==========================================
# Text normalization
# ==========================================

def normalize_text(
    text: str
) -> list[str]:

    return re.findall(
        r"[a-zA-Z]+",
        text.lower()
    )


def normalize_string(
    text: str
) -> str:
    """
    Normalize text while keeping word order
    so multi-word concepts can be detected.
    """

    return " ".join(
        normalize_text(text)
    )


def get_meaningful_words(
    text: str
) -> set[str]:

    return {
        word
        for word in normalize_text(text)
        if word not in STOP_WORDS
        and len(word) > 2
    }


# ==========================================
# Topic concept score
# ==========================================

def calculate_topic_concept_score(
    topic: str,
    evidence: MedicalEvidence
) -> int:

    topic_key = topic.strip().lower()

    concepts = TOPIC_CONCEPTS.get(
        topic_key
    )

    # Unknown topic
    if not concepts:
        return 0

    title = normalize_string(
        evidence.title
    )

    content = normalize_string(
        evidence.content
    )

    score = 0

    for concept in concepts:

        normalized_concept = normalize_string(
            concept
        )

        # Strong concept match in title
        if normalized_concept in title:
            score += 5

        # Concept match in abstract
        if normalized_concept in content:
            score += 2

    return score


# ==========================================
# Direct title-topic score
# ==========================================

def calculate_title_topic_score(
    topic: str,
    evidence: MedicalEvidence
) -> int:
    """
    Give extra importance when words from
    the requested topic appear directly
    in the article title.
    """

    topic_words = get_meaningful_words(
        topic
    )

    title_words = set(
        normalize_text(
            evidence.title
        )
    )

    score = 0

    for word in topic_words:

        if word in title_words:
            score += 5

    return score


# ==========================================
# Domain score
# ==========================================

def calculate_domain_score(
    evidence: MedicalEvidence
) -> int:

    title_words = set(
        normalize_text(
            evidence.title
        )
    )

    content_words = set(
        normalize_text(
            evidence.content
        )
    )

    domain_score = 0

    for word in MENTAL_HEALTH_TERMS:

        # Stronger domain match in title
        if word in title_words:
            domain_score += 3

        # Domain match in abstract
        if word in content_words:
            domain_score += 1

    return domain_score


# ==========================================
# Student / population score
# ==========================================

def calculate_population_score(
    evidence: MedicalEvidence
) -> int:
    """
    Measure whether the article relates
    to student / academic populations.
    """

    title_words = set(
        normalize_text(
            evidence.title
        )
    )

    content_words = set(
        normalize_text(
            evidence.content
        )
    )

    population_score = 0

    for word in STUDENT_POPULATION_TERMS:

        # Strong population match in title
        if word in title_words:
            population_score += 3

        # Population match in abstract
        if word in content_words:
            population_score += 1

    return population_score


# ==========================================
# Context score
# ==========================================

def calculate_context_score(
    report_context: str,
    evidence: MedicalEvidence
) -> int:

    context_words = get_meaningful_words(
        report_context
    )

    title_words = set(
        normalize_text(
            evidence.title
        )
    )

    content_words = set(
        normalize_text(
            evidence.content
        )
    )

    context_score = 0

    for word in context_words:

        # Stronger context match in title
        if word in title_words:
            context_score += 2

        # Context match in abstract
        if word in content_words:
            context_score += 1

    return context_score


# ==========================================
# Evidence quality score
# ==========================================

def calculate_evidence_quality_score(
    evidence: MedicalEvidence
) -> int:
    """
    Give a small ranking bonus based on
    the apparent research study design.

    Evidence quality is used only as a
    ranking bonus. It does not determine
    whether an article is relevant.
    """

    text = normalize_string(
        f"{evidence.title} {evidence.content}"
    )

    # ======================================
    # Systematic review + meta-analysis
    # ======================================

    if (
        "systematic review" in text
        and
        "meta analysis" in text
    ):
        return 5

    # ======================================
    # Meta-analysis
    # ======================================

    if "meta analysis" in text:
        return 5

    # ======================================
    # Systematic review
    # ======================================

    if "systematic review" in text:
        return 4

    # ======================================
    # Randomized clinical / controlled trial
    # ======================================

    if (
        "randomized controlled trial" in text
        or
        "randomised controlled trial" in text
        or
        "randomized clinical trial" in text
        or
        "randomised clinical trial" in text
    ):
        return 4

    # ======================================
    # Longitudinal / cohort / prospective
    # ======================================

    if (
        "longitudinal study" in text
        or
        "cohort study" in text
        or
        "prospective study" in text
    ):
        return 3

    # ======================================
    # Cross-sectional
    # ======================================

    if (
        "cross sectional study" in text
        or
        "cross sectional" in text
    ):
        return 2

    # ======================================
    # Other relevant research
    # ======================================

    return 1


# ==========================================
# Final relevance score
# ==========================================

def calculate_relevance_score(
    topic: str,
    report_context: str,
    evidence: MedicalEvidence
) -> int:

    topic_score = calculate_topic_concept_score(
        topic,
        evidence
    )

    title_topic_score = calculate_title_topic_score(
        topic,
        evidence
    )

    context_score = calculate_context_score(
        report_context,
        evidence
    )

    domain_score = calculate_domain_score(
        evidence
    )

    population_score = calculate_population_score(
        evidence
    )

    quality_score = calculate_evidence_quality_score(
        evidence
    )

    return (
        topic_score
        +
        title_topic_score
        +
        context_score
        +
        domain_score
        +
        population_score
        +
        quality_score
    )


# ==========================================
# Rank medical evidence
# ==========================================

def rank_medical_evidence(
    topic: str,
    report_context: str,
    evidence_list: list[MedicalEvidence],
    top_k: int = 1,
    min_topic_score: int = 2,
    min_context_score: int = 2,
    min_domain_score: int = 2,
    min_population_score: int = 1
) -> list[MedicalEvidence]:

    scored_evidence = []

    for evidence in evidence_list:

        # ----------------------------------
        # Topic concept relevance
        # ----------------------------------

        topic_score = calculate_topic_concept_score(
            topic,
            evidence
        )

        # ----------------------------------
        # Direct topic match in title
        # ----------------------------------

        title_topic_score = calculate_title_topic_score(
            topic,
            evidence
        )

        # ----------------------------------
        # Report-context relevance
        # ----------------------------------

        context_score = calculate_context_score(
            report_context,
            evidence
        )

        # ----------------------------------
        # Mental-health domain relevance
        # ----------------------------------

        domain_score = calculate_domain_score(
            evidence
        )

        # ----------------------------------
        # Student / academic population
        # ----------------------------------

        population_score = calculate_population_score(
            evidence
        )

        # ----------------------------------
        # Evidence quality
        # ----------------------------------

        quality_score = calculate_evidence_quality_score(
            evidence
        )

        # ----------------------------------
        # Article must pass relevance
        # requirements
        # ----------------------------------

        if (
            topic_score >= min_topic_score
            and
            context_score >= min_context_score
            and
            domain_score >= min_domain_score
            and
            population_score >= min_population_score
        ):

            # ----------------------------------
            # Final ranking score
            # ----------------------------------

            final_score = (
                topic_score
                +
                title_topic_score
                +
                context_score
                +
                domain_score
                +
                population_score
                +
                quality_score
            )

            scored_evidence.append(
                (
                    final_score,
                    evidence
                )
            )

    # ======================================
    # Highest relevance + quality first
    # ======================================

    scored_evidence.sort(
        key=lambda item: item[0],
        reverse=True
    )

    # ======================================
    # Return best evidence
    # ======================================

    return [
        evidence
        for score, evidence
        in scored_evidence[:top_k]
    ]