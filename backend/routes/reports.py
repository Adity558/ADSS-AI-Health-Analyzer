from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Form
)

from fastapi.encoders import jsonable_encoder

from services.pdf_extractor import extract_text_from_pdf

from analyzers.report_analyzer import (
    analyze_medical_report
)

from config.analyzer_config import (
    ANALYZER_CONFIG
)

from ai.ai_analyzer import (
    analyze_report_with_ai
)

from retrieval.query_builder import (
    build_medical_queries
)

from retrieval.medical_retriever import (
    retrieve_medical_evidence
)

from retrieval.context_builder import (
    build_report_context
)

from retrieval.topic_builder import (
    build_topics_from_analysis
)

from synthesis.evidence_synthesizer import (
    synthesize_medical_evidence
)

from translation.translator import (
    translate_report
)


router = APIRouter(
    prefix="/reports",
    tags=["Medical Reports"]
)


# ============================================================
# EXTRACT REPORT
# ============================================================

@router.post("/extract")
async def extract_report(
    file: UploadFile = File(...)
):
    """
    Extract readable text from an uploaded PDF.
    """

    # --------------------------------------------------------
    # Validate filename
    # --------------------------------------------------------

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No file provided."
        )

    # --------------------------------------------------------
    # Validate PDF
    # --------------------------------------------------------

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are currently supported."
        )

    # --------------------------------------------------------
    # Read uploaded file
    # --------------------------------------------------------

    file_bytes = await file.read()

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    # --------------------------------------------------------
    # Extract text
    # --------------------------------------------------------

    try:

        text, extraction_method = (
            extract_text_from_pdf(
                file_bytes
            )
        )

    except Exception:

        raise HTTPException(
            status_code=400,
            detail=(
                "No readable text was found in the PDF. "
                "The document may be scanned or image-based."
            )
        )

    # --------------------------------------------------------
    # Validate extracted text
    # --------------------------------------------------------

    if not text:

        raise HTTPException(
            status_code=422,
            detail=(
                "No readable text could be extracted "
                "from the PDF."
            )
        )

    # --------------------------------------------------------
    # Return extracted report
    # --------------------------------------------------------

    return {
        "status": "success",
        "filename": file.filename,
        "content_type": file.content_type,
        "characters": len(text),
        "extraction_method": extraction_method,
        "text": text
    }


# ============================================================
# ANALYZE REPORT
# ============================================================

@router.post("/analyze")
async def analyze_report(
    file: UploadFile = File(...),
    language: str = Form("English")
):
    """
    Analyze a complete medical report.

    Supported languages:
        - English
        - Hindi

    The report is analyzed first.
    Translation happens only after the final
    report has been created.
    """

    # ========================================================
    # Validate filename
    # ========================================================

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="No file provided."
        )

    # ========================================================
    # Validate PDF
    # ========================================================

    if not file.filename.lower().endswith(".pdf"):

        raise HTTPException(
            status_code=400,
            detail="Only PDF files are currently supported."
        )

    # ========================================================
    # Validate language
    # ========================================================

    language = language.strip().lower()

    if language not in {
        "english",
        "hindi"
    }:

        raise HTTPException(
            status_code=400,
            detail=(
                "Only English and Hindi are "
                "currently supported."
            )
        )

    # ========================================================
    # Read uploaded PDF
    # ========================================================

    file_bytes = await file.read()

    if not file_bytes:

        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    try:

        # ====================================================
        # Step 1: Extract PDF text
        # ====================================================

        text, extraction_method = (
            extract_text_from_pdf(
                file_bytes
            )
        )

        if not text:

            raise HTTPException(
                status_code=422,
                detail=(
                    "No readable text could be "
                    "extracted from the PDF."
                )
            )

        # ====================================================
        # Step 2: Analyze complete medical report
        # ====================================================

        analysis = analyze_medical_report(
            text
        )

        # ====================================================
        # Step 3: Build report context
        # ====================================================

        report_context = (
            build_report_context(
                analysis
            )
        )

        # ====================================================
        # Step 4: AI Analysis
        # ====================================================

        ai_analysis = None

        if ANALYZER_CONFIG["ai_analysis"]:

            ai_analysis = (
                analyze_report_with_ai(
                    analysis
                )
            )

        # ====================================================
        # Step 5: Medical Retrieval
        # ====================================================

        medical_retrieval = None

        if ANALYZER_CONFIG["medical_retrieval"]:

            # ------------------------------------------------
            # Build canonical topics
            # ------------------------------------------------

            topics = (
                build_topics_from_analysis(
                    analysis
                )
            )

            # ------------------------------------------------
            # Build PubMed queries
            # ------------------------------------------------

            queries = (
                build_medical_queries(
                    topics
                )
            )

            # ------------------------------------------------
            # Retrieve medical evidence
            # ------------------------------------------------

            medical_retrieval = (
                retrieve_medical_evidence(
                    topics=topics,
                    queries=queries,
                    report_context=report_context,
                    top_k=1
                )
            )

        # ====================================================
        # Step 6: Evidence Synthesis
        # ====================================================

        evidence_synthesis = None

        if medical_retrieval is not None:

            evidence_synthesis = (
                synthesize_medical_evidence(
                    analysis=analysis,
                    medical_retrieval=(
                        medical_retrieval
                    )
                )
            )

    # ========================================================
    # HTTP Exceptions
    # ========================================================

    except HTTPException:
        raise

    # ========================================================
    # Unexpected Errors
    # ========================================================

    except Exception as error:

        import traceback

        print(
            "REPORT ANALYSIS ERROR:",
            error
        )

        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=(
                "Unable to analyze the "
                "medical report."
            )
        )

    # ========================================================
    # Step 7: Build final report
    # ========================================================

    final_report = {

        "status": "success",

        "filename": file.filename,

        "extraction_method": extraction_method,

        "analysis": analysis,

        "ai_analysis": ai_analysis,

        "medical_retrieval": medical_retrieval,

        "evidence_synthesis": evidence_synthesis
    }

    # ========================================================
    # IMPORTANT FIX
    #
    # Convert Pydantic/custom objects into normal
    # JSON-compatible dictionaries/lists/values.
    #
    # This MUST happen before translation.
    # ========================================================

    final_report = jsonable_encoder(
        final_report
    )

    # ========================================================
    # Step 8: Translation
    # ========================================================

    if language == "hindi":

        try:

            print(
                "TRANSLATION REQUEST RECEIVED"
            )

            final_report = translate_report(
                report=final_report,
                language="Hindi"
            )

        except Exception as error:

            import traceback

            print(
                "TRANSLATION ERROR:",
                error
            )

            traceback.print_exc()

            raise HTTPException(
                status_code=500,
                detail=(
                    "Medical report analysis was "
                    "successful, but Hindi "
                    "translation failed."
                )
            )

    # ========================================================
    # Step 9: Return final report
    # ========================================================

    return final_report