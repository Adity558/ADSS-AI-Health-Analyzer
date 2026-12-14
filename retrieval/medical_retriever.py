import requests
import xml.etree.ElementTree as ET

from schemas.retrieval_schema import (
    MedicalEvidence,
    MedicalRetrievalResult,
    TopicEvidenceResult
)

from retrieval.relevance_ranker import rank_medical_evidence
from retrieval.evidence_processor import process_abstract


# ==========================================
# PubMed API URLs
# ==========================================

ESEARCH_URL = (
    "https://eutils.ncbi.nlm.nih.gov/"
    "entrez/eutils/esearch.fcgi"
)

EFETCH_URL = (
    "https://eutils.ncbi.nlm.nih.gov/"
    "entrez/eutils/efetch.fcgi"
)


# ==========================================
# Search PubMed
# ==========================================

def search_pubmed(
    query: str,
    max_results: int = 5
) -> list[str]:

    params = {
        "db": "pubmed",
        "term": query,
        "retmode": "json",
        "retmax": max_results,
        "sort": "relevance"
    }

    response = requests.get(
        ESEARCH_URL,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    pmids = data.get(
        "esearchresult",
        {}
    ).get(
        "idlist",
        []
    )

    return pmids


# ==========================================
# Fetch PubMed Articles
# ==========================================

def fetch_pubmed_articles(
    pmids: list[str]
) -> list[MedicalEvidence]:

    if not pmids:
        return []

    params = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml"
    }

    response = requests.get(
        EFETCH_URL,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    root = ET.fromstring(
        response.content
    )

    evidence = []

    for article in root.findall(
        ".//PubmedArticle"
    ):

        # ==================================
        # PMID
        # ==================================

        pmid_element = article.find(
            ".//PMID"
        )

        if pmid_element is None:
            continue

        pmid = pmid_element.text or ""

        # ==================================
        # Article title
        # ==================================

        title_element = article.find(
            ".//ArticleTitle"
        )

        title = (
            "".join(
                title_element.itertext()
            ).strip()
            if title_element is not None
            else "Untitled PubMed article"
        )

        # ==================================
        # Abstract
        # ==================================

        abstract_elements = article.findall(
            ".//Abstract/AbstractText"
        )

        abstract_parts = []

        for element in abstract_elements:

            text = "".join(
                element.itertext()
            ).strip()

            if text:
                abstract_parts.append(
                    text
                )

        abstract = " ".join(
            abstract_parts
        )

        # Skip articles without abstract
        if not abstract:
            continue

        # ==================================
        # Process abstract
        # ==================================

        processed = process_abstract(
            abstract
        )

        # ==================================
        # Create evidence object
        # ==================================

        evidence.append(
            MedicalEvidence(

                title=title,

                # Detected by evidence_processor.py
                study_type=processed[
                    "study_type"
                ],

                source="PubMed",

                # Full abstract remains internal
                content=abstract,

                # Professional short summary
                summary=processed[
                    "summary"
                ],

                # Result / conclusion focused findings
                key_findings=processed[
                    "key_findings"
                ],

                url=(
                    "https://pubmed.ncbi.nlm.nih.gov/"
                    f"{pmid}/"
                )
            )
        )

    return evidence


# ==========================================
# Complete Medical Retrieval Pipeline
# ==========================================

def retrieve_medical_evidence(
    topics: list[str],
    queries: list[str],
    report_context: str,
    top_k: int = 1
) -> MedicalRetrievalResult:

    results = []

    # Used to prevent the same article
    # from being assigned to multiple topics
    seen_urls = set()

    # Pair every topic with its query
    for topic, query in zip(
        topics,
        queries
    ):

        # ==================================
        # Step 1: Search PubMed
        # ==================================

        pmids = search_pubmed(
            query=query,
            max_results=5
        )

        # ==================================
        # Step 2: Fetch PubMed articles
        # ==================================

        evidence_list = fetch_pubmed_articles(
            pmids=pmids
        )

        # ==================================
        # Step 3: Remove already-used article
        # ==================================

        available_evidence = [
            evidence
            for evidence in evidence_list
            if evidence.url not in seen_urls
        ]

        # ==================================
        # Step 4: Rank evidence
        # ==================================

        ranked_evidence = rank_medical_evidence(
            topic=topic,
            report_context=report_context,
            evidence_list=available_evidence,
            top_k=top_k
        )

        # ==================================
        # Step 5: Select best article
        # ==================================

        best_evidence = (
            ranked_evidence[0]
            if ranked_evidence
            else None
        )

        # Remember selected article
        if (
            best_evidence is not None
            and best_evidence.url
        ):
            seen_urls.add(
                best_evidence.url
            )

        # ==================================
        # Step 6: Match topic → evidence
        # ==================================

        results.append(
            TopicEvidenceResult(
                topic=topic,
                evidence=best_evidence
            )
        )

    # ======================================
    # Final retrieval result
    # ======================================

    return MedicalRetrievalResult(
        source="PubMed",
        results=results
    )