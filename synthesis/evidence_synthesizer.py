import re

from schemas.synthesis_schema import (
    EvidenceSynthesisItem,
    EvidenceSynthesisResult
)

from schemas.retrieval_schema import (
    MedicalRetrievalResult
)


# ==========================================
# Strong limited / inconclusive indicators
# ==========================================

LIMITED_EVIDENCE_INDICATORS = {
    "no significant association",
    "no significant associations",
    "not significantly associated",
    "no evidence of association",
    "no clear association",
    "inconclusive",
    "insufficient evidence",
    "evidence was insufficient",
    "evidence is insufficient",
    "no clear evidence",
    "failed to demonstrate",
    "did not demonstrate"
}


# ==========================================
# Caution indicators
# ==========================================

CAUTION_EVIDENCE_INDICATORS = {
    "considerable heterogeneity",
    "high heterogeneity",
    "findings should be considered cautiously",
    "results should be interpreted cautiously",
    "more research is needed",
    "further research is needed",
    "more rigorous studies are needed",
    "limited evidence"
}


# ==========================================
# Topic concepts
# ==========================================

TOPIC_RELATIONSHIP_CONCEPTS = {

    "anxiety": {
        "anxiety",
        "anxious"
    },

    "depression": {
        "depression",
        "depressive"
    },

    "stress": {
        "stress",
        "psychological stress",
        "distress"
    },

    "sleep difficulties": {
        "sleep",
        "poor sleep",
        "sleep quality",
        "sleep disturbance",
        "insomnia"
    },

    "concentration difficulties": {
        "concentration",
        "attention",
        "cognitive",
        "cognitive impairment",
        "cognitive deficits"
    },

    "counseling": {
        "counseling",
        "counselling",
        "psychotherapy",
        "therapy",
        "cognitive behavioral",
        "cognitive behavioural",
        "psychological intervention"
    },

    "academic stress": {
        "academic stress",
        "academic workload",
        "academic pressure",
        "academic performance",
        "examination stress",
        "exam stress"
    }
}


# ==========================================
# Normalize text
# ==========================================

def normalize_text(
    text: str
) -> str:
    """
    Normalize text for relationship matching.
    """

    if not text:
        return ""

    text = text.lower()

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ==========================================
# Build report context for topic
# ==========================================

def build_topic_report_context(
    topic: str,
    analysis
) -> str:
    """
    Build short report-grounded context for
    one canonical retrieval topic.
    """

    topic_lower = topic.strip().lower()

    parts = []


    # ======================================
    # Anxiety
    # ======================================

    if topic_lower == "anxiety":

        anxiety = analysis.adss.anxiety

        if anxiety:

            parts.append(
                f"The report documents an anxiety "
                f"score of {anxiety.score} with "
                f"{anxiety.severity} severity."
            )

        relevant_findings = [
            finding
            for finding in analysis.findings
            if "anxiety" in finding.lower()
        ]

        parts.extend(
            relevant_findings
        )


    # ======================================
    # Depression
    # ======================================

    elif topic_lower == "depression":

        depression = analysis.adss.depression

        if depression:

            parts.append(
                f"The report documents a depression "
                f"score of {depression.score} with "
                f"{depression.severity} severity."
            )


    # ======================================
    # Stress
    # ======================================

    elif topic_lower == "stress":

        stress = analysis.adss.stress

        if stress:

            parts.append(
                f"The report documents a stress "
                f"score of {stress.score} with "
                f"{stress.severity} severity."
            )

        relevant_symptoms = [
            symptom
            for symptom in analysis.symptoms
            if (
                "stress" in symptom.lower()
                or
                "tension" in symptom.lower()
                or
                "overthinking" in symptom.lower()
            )
        ]

        parts.extend(
            relevant_symptoms
        )


    # ======================================
    # Sleep difficulties
    # ======================================

    elif topic_lower == "sleep difficulties":

        relevant_symptoms = [
            symptom
            for symptom in analysis.symptoms
            if (
                "sleep" in symptom.lower()
                or
                "insomnia" in symptom.lower()
            )
        ]

        relevant_findings = [
            finding
            for finding in analysis.findings
            if (
                "sleep" in finding.lower()
                or
                "insomnia" in finding.lower()
            )
        ]

        parts.extend(
            relevant_symptoms
        )

        parts.extend(
            relevant_findings
        )


    # ======================================
    # Concentration difficulties
    # ======================================

    elif topic_lower == "concentration difficulties":

        relevant_symptoms = [
            symptom
            for symptom in analysis.symptoms
            if (
                "concentrat" in symptom.lower()
                or
                "attention" in symptom.lower()
            )
        ]

        relevant_findings = [
            finding
            for finding in analysis.findings
            if (
                "concentrat" in finding.lower()
                or
                "attention" in finding.lower()
            )
        ]

        parts.extend(
            relevant_symptoms
        )

        parts.extend(
            relevant_findings
        )


    # ======================================
    # Counseling
    # ======================================

    elif topic_lower == "counseling":

        relevant_advice = [
            advice
            for advice in analysis.doctor_advice
            if (
                "counsel" in advice.lower()
                or
                "therapy" in advice.lower()
                or
                "psychotherapy" in advice.lower()
            )
        ]

        parts.extend(
            relevant_advice
        )


    # ======================================
    # Academic stress
    # ======================================

    elif topic_lower == "academic stress":

        relevant_symptoms = [
            symptom
            for symptom in analysis.symptoms
            if (
                "exam" in symptom.lower()
                or
                "academic" in symptom.lower()
            )
        ]

        relevant_advice = [
            advice
            for advice in analysis.doctor_advice
            if (
                "academic" in advice.lower()
                or
                "workload" in advice.lower()
            )
        ]

        relevant_issues = [
            issue
            for issue in analysis.other_issues
            if (
                "academic" in issue.lower()
                or
                "workload" in issue.lower()
            )
        ]

        parts.extend(
            relevant_symptoms
        )

        parts.extend(
            relevant_advice
        )

        parts.extend(
            relevant_issues
        )


    # ======================================
    # Remove duplicates
    # ======================================

    unique_parts = []

    for part in parts:

        cleaned = str(
            part
        ).strip()

        if (
            cleaned
            and
            cleaned not in unique_parts
        ):

            unique_parts.append(
                cleaned
            )


    # ======================================
    # Fallback
    # ======================================

    if not unique_parts:

        return (
            f"The medical report contains "
            f"information relevant to {topic}."
        )


    # ======================================
    # Final report context
    # ======================================

    return " ".join(
        unique_parts
    )


# ==========================================
# Build evidence interpretation
# ==========================================

def build_evidence_interpretation(
    evidence
) -> str:
    """
    Build a conservative description of
    the retrieved PubMed evidence.

    The wording describes the research only
    and does not make patient-specific causal
    or diagnostic claims.
    """

    study_type = (
        evidence.study_type
        or "Research Study"
    )


    # ======================================
    # Prefer key finding
    # ======================================

    if evidence.key_findings:

        finding = evidence.key_findings[
            0
        ].strip()

        return (
            f"The retrieved {study_type.lower()} "
            f"found: {finding}"
        )


    # ======================================
    # Fallback to summary
    # ======================================

    if evidence.summary:

        summary = evidence.summary.strip()

        return (
            f"The retrieved {study_type.lower()} "
            f"reports: {summary}"
        )


    # ======================================
    # Final fallback
    # ======================================

    return (
        f"A relevant {study_type.lower()} "
        f"was retrieved from PubMed."
    )


# ==========================================
# Detect strongly limited evidence
# ==========================================

def has_limited_evidence(
    evidence
) -> bool:
    """
    Detect whether the primary research finding
    is explicitly negative or inconclusive.

    Study caution statements alone do not make
    the evidence relationship limited.
    """

    if not evidence.key_findings:
        return False


    # ======================================
    # Use primary finding
    # ======================================

    primary_finding = normalize_text(
        evidence.key_findings[0]
    )


    # ======================================
    # Detect explicit negative/inconclusive
    # result
    # ======================================

    return any(
        indicator in primary_finding
        for indicator in LIMITED_EVIDENCE_INDICATORS
    )


# ==========================================
# Detect caution statements
# ==========================================

def has_caution_evidence(
    evidence
) -> bool:
    """
    Detect study limitations or cautionary
    statements.

    Caution does not automatically mean that
    the research is unrelated or inconclusive.
    """

    text_parts = []


    # ======================================
    # Summary
    # ======================================

    if evidence.summary:

        text_parts.append(
            evidence.summary
        )


    # ======================================
    # Key findings
    # ======================================

    if evidence.key_findings:

        text_parts.extend(
            evidence.key_findings
        )


    # ======================================
    # Combined evidence text
    # ======================================

    evidence_text = normalize_text(
        " ".join(
            text_parts
        )
    )


    # ======================================
    # Detect caution
    # ======================================

    return any(
        indicator in evidence_text
        for indicator in CAUTION_EVIDENCE_INDICATORS
    )


# ==========================================
# Calculate topic relationship score
# ==========================================

def calculate_topic_relationship_score(
    topic: str,
    evidence
) -> int:
    """
    Measure how directly the selected evidence
    discusses the canonical report topic.

    Title matches receive the strongest weight,
    followed by key findings and then summary.
    """

    topic_key = topic.strip().lower()

    concepts = TOPIC_RELATIONSHIP_CONCEPTS.get(
        topic_key,
        set()
    )


    # ======================================
    # Unknown topic
    # ======================================

    if not concepts:

        return 0


    # ======================================
    # Build evidence text
    # ======================================

    title = normalize_text(
        evidence.title
    )

    summary = normalize_text(
        evidence.summary or ""
    )

    findings = normalize_text(
        " ".join(
            evidence.key_findings
        )
    )


    # ======================================
    # Relationship score
    # ======================================

    score = 0


    # ======================================
    # Concept matching
    # ======================================

    for concept in concepts:

        normalized_concept = normalize_text(
            concept
        )


        # ----------------------------------
        # Title
        # ----------------------------------

        if normalized_concept in title:

            score += 3


        # ----------------------------------
        # Key findings
        # ----------------------------------

        if normalized_concept in findings:

            score += 2


        # ----------------------------------
        # Summary
        # ----------------------------------

        if normalized_concept in summary:

            score += 1


    return score


# ==========================================
# Determine relationship
# ==========================================

def determine_relationship(
    topic: str,
    report_context: str,
    evidence
) -> str:
    """
    Determine how closely the retrieved
    research evidence relates to the
    report topic.

    Possible values:

    consistent
        Research directly addresses the same
        phenomenon documented in the report.

    related
        Research concerns the same general
        topic, but the selected finding does
        not directly establish the individual's
        report-specific relationship.

    limited
        The primary research finding is
        explicitly negative, inconclusive,
        insufficient, or the evidence has
        very weak topic relevance.
    """


    # ======================================
    # No evidence
    # ======================================

    if evidence is None:

        return "limited"


    # ======================================
    # Explicit negative / inconclusive
    # primary finding
    # ======================================

    if has_limited_evidence(
        evidence
    ):

        return "limited"


    # ======================================
    # Calculate topic relationship
    # ======================================

    topic_score = (
        calculate_topic_relationship_score(
            topic=topic,
            evidence=evidence
        )
    )


    # ======================================
    # No meaningful topic match
    # ======================================

    if topic_score <= 0:

        return "limited"


    # ======================================
    # Detect caution
    # ======================================

    caution = has_caution_evidence(
        evidence
    )


    # ======================================
    # Strong direct relationship
    # ======================================

    if topic_score >= 8:

        # A strong direct topic match remains
        # meaningful even when the study also
        # contains an appropriate limitation
        # or caution statement.

        return "consistent"


    # ======================================
    # Moderate relationship
    # ======================================

    if topic_score >= 4:

        # Caution does not make otherwise
        # relevant evidence "limited".
        #
        # We conservatively classify the
        # relationship as related.

        if caution:

            return "related"

        return "related"


    # ======================================
    # Weak but relevant relationship
    # ======================================

    return "related"


# ==========================================
# Synthesize medical evidence
# ==========================================

def synthesize_medical_evidence(
    analysis,
    medical_retrieval: MedicalRetrievalResult
) -> EvidenceSynthesisResult:
    """
    Connect structured report information
    with PubMed evidence already selected
    by the retrieval pipeline.

    This function:

    - does not perform another PubMed search
    - does not make a diagnosis
    - does not prescribe treatment
    - does not infer patient-specific causation
    """

    synthesis_results = []


    # ======================================
    # Process retrieval results
    # ======================================

    for result in medical_retrieval.results:

        topic = result.topic

        evidence = result.evidence


        # ==================================
        # Skip missing evidence
        # ==================================

        if evidence is None:

            continue


        # ==================================
        # Build report context
        # ==================================

        report_context = (
            build_topic_report_context(
                topic=topic,
                analysis=analysis
            )
        )


        # ==================================
        # Build evidence interpretation
        # ==================================

        evidence_interpretation = (
            build_evidence_interpretation(
                evidence
            )
        )


        # ==================================
        # Determine relationship
        # ==================================

        relationship = (
            determine_relationship(
                topic=topic,
                report_context=report_context,
                evidence=evidence
            )
        )


        # ==================================
        # Create synthesis item
        # ==================================

        synthesis_results.append(
            EvidenceSynthesisItem(

                topic=topic,

                report_context=(
                    report_context
                ),

                evidence_interpretation=(
                    evidence_interpretation
                ),

                relationship=(
                    relationship
                ),

                study_type=(
                    evidence.study_type
                ),

                source=(
                    evidence.source
                ),

                article_title=(
                    evidence.title
                ),

                article_url=(
                    evidence.url
                )
            )
        )


    # ======================================
    # Final synthesis result
    # ======================================

    return EvidenceSynthesisResult(
        results=synthesis_results
    )