import re


# ==========================================
# Study type patterns
# ==========================================

STUDY_TYPE_PATTERNS = [
    (
        "Systematic Review and Meta-Analysis",
        (
            "systematic review",
            "meta-analysis"
        )
    ),
    (
        "Meta-Analysis",
        (
            "meta-analysis",
        )
    ),
    (
        "Systematic Review",
        (
            "systematic review",
        )
    ),
    (
        "Randomized Clinical Trial",
        (
            "randomized clinical trial",
            "randomised clinical trial"
        )
    ),
    (
        "Randomized Controlled Trial",
        (
            "randomized controlled trial",
            "randomised controlled trial"
        )
    ),
    (
        "Longitudinal Study",
        (
            "longitudinal study",
            "longitudinal analysis"
        )
    ),
    (
        "Cohort Study",
        (
            "cohort study",
            "prospective cohort",
            "retrospective cohort"
        )
    ),
    (
        "Cross-Sectional Study",
        (
            "cross-sectional study",
            "cross sectional study",
            "cross-sectional"
        )
    )
]


# ==========================================
# Result / conclusion indicators
# ==========================================

RESULT_INDICATORS = {
    "result",
    "results",
    "found",
    "showed",
    "demonstrated",
    "associated",
    "association",
    "significant",
    "significantly",
    "prevalence",
    "improved",
    "reduced",
    "increased",
    "higher",
    "lower",
    "effective",
    "effectiveness",
    "relationship",
    "correlation",
    "concluded",
    "conclusion",
    "suggest",
    "suggested",
    "indicate",
    "indicated",
    "remission",
    "effect size",
    "odds ratio",
    "confidence interval"
}


# ==========================================
# Objective indicators
# ==========================================

OBJECTIVE_INDICATORS = {
    "the aim of this study",
    "the aim of this review",
    "the aim of this investigation",
    "the objective of this study",
    "the objective of this review",
    "this study aimed",
    "this review aimed",
    "this study aims",
    "this review aims",
    "we aimed to",
    "we sought to",
    "the purpose of this study",
    "the purpose of this review",
    "the purpose was",
    "to estimate",
    "to assess",
    "to evaluate",
    "to examine",
    "to investigate",
    "to determine",
    "to explore",
    "to identify",
    "to compare",
    "to characterize",
    "to review the literature"
}


# ==========================================
# Method indicators
# ==========================================

METHOD_INDICATORS = {
    "database",
    "databases",
    "searched",
    "search strategy",
    "search was conducted",
    "eligible for inclusion",
    "inclusion criteria",
    "exclusion criteria",
    "prisma",
    "registration number",
    "web of science",
    "medline",
    "embase",
    "psycinfo",
    "cochrane",
    "data were synthesized",
    "data were extracted",
    "random effect model",
    "random effects model",
    "fixed effect model",
    "fixed effects model",
    "statistical analysis",
    "regression analysis",
    "participants were recruited",
    "patients were recruited",
    "students were recruited",
    "questionnaire was administered",
    "questionnaires were administered"
}


# ==========================================
# Sentence splitting
# ==========================================

def split_into_sentences(
    text: str
) -> list[str]:
    """
    Split PubMed abstract into individual sentences.
    """

    if not text:
        return []

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text.strip()
    )

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


# ==========================================
# Text normalization
# ==========================================

def normalize_text(
    text: str
) -> str:
    """
    Normalize text for simple matching.
    """

    return re.sub(
        r"\s+",
        " ",
        text.lower()
    ).strip()


# ==========================================
# Detect study type
# ==========================================

def detect_study_type(
    text: str
) -> str:
    """
    Detect the apparent study design from
    the PubMed abstract.
    """

    normalized = normalize_text(
        text
    )

    # Systematic review + meta-analysis
    if (
        "systematic review" in normalized
        and
        (
            "meta-analysis" in normalized
            or
            "meta analysis" in normalized
        )
    ):
        return "Systematic Review and Meta-Analysis"

    for study_type, patterns in STUDY_TYPE_PATTERNS:

        for pattern in patterns:

            if pattern in normalized:
                return study_type

    return "Other Research Study"


# ==========================================
# Objective sentence detection
# ==========================================

def is_objective_sentence(
    sentence: str
) -> bool:
    """
    Detect sentences describing the aim,
    objective, or purpose of the research.
    """

    normalized = normalize_text(
        sentence
    )

    return any(
        indicator in normalized
        for indicator in OBJECTIVE_INDICATORS
    )


# ==========================================
# Method sentence detection
# ==========================================

def is_method_sentence(
    sentence: str
) -> bool:
    """
    Detect sentences mainly describing
    research methodology.
    """

    normalized = normalize_text(
        sentence
    )

    return any(
        indicator in normalized
        for indicator in METHOD_INDICATORS
    )


# ==========================================
# Result sentence score
# ==========================================

def calculate_finding_score(
    sentence: str
) -> int:
    """
    Score sentences that appear to contain
    actual research findings or conclusions.
    """

    normalized = normalize_text(
        sentence
    )

    score = 0

    for indicator in RESULT_INDICATORS:

        if indicator in normalized:
            score += 1

    return score


# ==========================================
# Extract key findings
# ==========================================

def extract_key_findings(
    sentences: list[str],
    max_key_findings: int = 3
) -> list[str]:
    """
    Extract result/conclusion-oriented sentences
    while excluding objectives and methodology.
    """

    candidates = []

    for index, sentence in enumerate(
        sentences
    ):

        # ----------------------------------
        # Remove objectives
        # ----------------------------------

        if is_objective_sentence(
            sentence
        ):
            continue

        # ----------------------------------
        # Remove methodology
        # ----------------------------------

        if is_method_sentence(
            sentence
        ):
            continue

        # ----------------------------------
        # Calculate finding strength
        # ----------------------------------

        finding_score = calculate_finding_score(
            sentence
        )

        if finding_score > 0:

            candidates.append(
                (
                    finding_score,
                    index,
                    sentence
                )
            )

    # ======================================
    # Strongest findings first
    # ======================================

    candidates.sort(
        key=lambda item: (
            -item[0],
            item[1]
        )
    )

    findings = []

    for _, _, sentence in candidates:

        if sentence not in findings:

            findings.append(
                sentence
            )

        if len(findings) >= max_key_findings:
            break

    return findings


# ==========================================
# Build summary
# ==========================================

def build_summary(
    sentences: list[str],
    max_summary_sentences: int = 2
) -> str | None:
    """
    Build a concise article summary.

    Methodology-heavy sentences are avoided,
    but objective/background sentences may
    remain because they can provide useful
    context for the article summary.
    """

    summary_sentences = []

    for sentence in sentences:

        # Avoid methodology-heavy sentences
        if is_method_sentence(
            sentence
        ):
            continue

        summary_sentences.append(
            sentence
        )

        if (
            len(summary_sentences)
            >= max_summary_sentences
        ):
            break

    # Fallback
    if not summary_sentences:

        summary_sentences = sentences[
            :max_summary_sentences
        ]

    if not summary_sentences:
        return None

    return " ".join(
        summary_sentences
    )


# ==========================================
# Fallback findings
# ==========================================

def build_fallback_findings(
    sentences: list[str],
    max_key_findings: int
) -> list[str]:
    """
    Provide fallback sentences only when
    no result-oriented findings were detected.

    Objectives and methods remain excluded.
    """

    fallback = []

    for sentence in sentences:

        if is_objective_sentence(
            sentence
        ):
            continue

        if is_method_sentence(
            sentence
        ):
            continue

        if sentence not in fallback:

            fallback.append(
                sentence
            )

        if len(fallback) >= max_key_findings:
            break

    return fallback


# ==========================================
# Process PubMed abstract
# ==========================================

def process_abstract(
    abstract: str,
    max_summary_sentences: int = 2,
    max_key_points: int = 3
) -> dict:
    """
    Convert a PubMed abstract into a
    structured professional evidence summary.

    Returns:
        study_type
        summary
        key_findings
        key_points
    """

    sentences = split_into_sentences(
        abstract
    )

    if not sentences:

        return {
            "study_type": "Unknown",
            "summary": None,
            "key_findings": [],
            "key_points": []
        }

    # ======================================
    # Detect study type
    # ======================================

    study_type = detect_study_type(
        abstract
    )

    # ======================================
    # Build summary
    # ======================================

    summary = build_summary(
        sentences=sentences,
        max_summary_sentences=max_summary_sentences
    )

    # ======================================
    # Extract actual findings
    # ======================================

    key_findings = extract_key_findings(
        sentences=sentences,
        max_key_findings=max_key_points
    )

    # ======================================
    # Fallback
    # ======================================

    if not key_findings:

        key_findings = build_fallback_findings(
            sentences=sentences,
            max_key_findings=max_key_points
        )

    # ======================================
    # Final processed evidence
    # ======================================

    return {
        "study_type": study_type,
        "summary": summary,
        "key_findings": key_findings,

        # Temporary backward compatibility
        "key_points": key_findings
    }