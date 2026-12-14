from flask import Blueprint, render_template, request, send_file, jsonify

from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

from web.services.fastapi_client import analyze_report
from web.database.mongodb import reports_collection

from translation.translator import translate_report


reports_bp = Blueprint(
    "reports",
    __name__
)


# ============================================================
# ANALYZE MEDICAL REPORT
# ============================================================

@reports_bp.route("/reports/analyze", methods=["GET", "POST"])
def analyze():

    # --------------------------------------------------------
    # GET
    # --------------------------------------------------------

    if request.method == "GET":
        return render_template("dashboard.html")


    # --------------------------------------------------------
    # Check uploaded file
    # --------------------------------------------------------

    if "file" not in request.files:

        return render_template(
            "dashboard.html",
            error="Please select a medical PDF."
        )


    file = request.files["file"]


    # --------------------------------------------------------
    # Check filename
    # --------------------------------------------------------

    if not file.filename:

        return render_template(
            "dashboard.html",
            error="Please select a medical PDF."
        )


    # --------------------------------------------------------
    # Validate PDF
    # --------------------------------------------------------

    if not file.filename.lower().endswith(".pdf"):

        return render_template(
            "dashboard.html",
            error="Only PDF files are supported."
        )


    try:

        # ----------------------------------------------------
        # Read PDF
        # ----------------------------------------------------

        file_bytes = file.read()


        if not file_bytes:

            return render_template(
                "dashboard.html",
                error="Uploaded PDF is empty."
            )


        # ----------------------------------------------------
        # Send PDF to FastAPI
        # ----------------------------------------------------

        result = analyze_report(
            file_bytes=file_bytes,
            filename=file.filename,
            content_type=file.content_type or "application/pdf"
        )


        # ----------------------------------------------------
        # Save result to MongoDB
        # ----------------------------------------------------

        report_document = {
            "filename": file.filename,
            "result": result,
            "created_at": datetime.now(timezone.utc)
        }


        insert_result = reports_collection.insert_one(
            report_document
        )


        report_id = str(
            insert_result.inserted_id
        )


        print("----------------------------------------")
        print("MongoDB: Report saved successfully")
        print("Report ID:", report_id)
        print("Filename:", file.filename)
        print("----------------------------------------")


        # ----------------------------------------------------
        # Show result
        # ----------------------------------------------------

        return render_template(
            "result.html",
            result=result,
            filename=file.filename,
            report_id=report_id
        )


    except Exception as error:

        print("----------------------------------------")
        print("REPORT ERROR")
        print(type(error).__name__)
        print(error)
        print("----------------------------------------")


        return render_template(
            "dashboard.html",
            error=str(error)
        )


# ============================================================
# TRANSLATE REPORT TO HINDI
# ============================================================

@reports_bp.route("/reports/translate", methods=["POST"])
def translate():

    try:

        report = request.get_json()


        if not report:

            return jsonify({
                "success": False,
                "error": "No report data received."
            }), 400


        translated_report = translate_report(
            report=report,
            language="Hindi"
        )


        return jsonify({
            "success": True,
            "report": translated_report
        })


    except Exception as error:

        print("----------------------------------------")
        print("TRANSLATION ERROR")
        print(type(error).__name__)
        print(error)
        print("----------------------------------------")


        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


# ============================================================
# PDF FONT
# ============================================================

def _get_pdf_font():

    """
    Find a Unicode font that can render both English
    and Hindi text.

    Windows commonly has Nirmala UI.
    """

    possible_fonts = [

        # Windows
        r"C:\Windows\Fonts\Nirmala.ttf",
        r"C:\Windows\Fonts\NirmalaUI.ttf",
        r"C:\Windows\Fonts\NirmalaUI-Bold.ttf",

        # Common Devanagari fonts
        r"C:\Windows\Fonts\mangal.ttf",
        r"C:\Windows\Fonts\NotoSansDevanagari-Regular.ttf",

    ]


    for font_path in possible_fonts:

        if Path(font_path).exists():

            return font_path


    return None


# ============================================================
# FLATTEN REPORT
# ============================================================

def _flatten_report(
    value,
    prefix=""
):
    """
    Convert nested report JSON into readable
    title/value pairs for PDF/DOCX generation.
    """

    rows = []


    if isinstance(value, dict):

        for key, item in value.items():

            current_key = (
                f"{prefix} → {key}"
                if prefix
                else key
            )


            if isinstance(item, (dict, list)):

                rows.extend(
                    _flatten_report(
                        item,
                        current_key
                    )
                )

            else:

                rows.append(
                    (
                        current_key,
                        str(item)
                    )
                )


    elif isinstance(value, list):

        for index, item in enumerate(value, start=1):

            current_key = (
                f"{prefix} → {index}"
                if prefix
                else str(index)
            )


            if isinstance(item, (dict, list)):

                rows.extend(
                    _flatten_report(
                        item,
                        current_key
                    )
                )

            else:

                rows.append(
                    (
                        current_key,
                        str(item)
                    )
                )


    else:

        rows.append(
            (
                prefix,
                str(value)
            )
        )


    return rows


# ============================================================
# DOWNLOAD PDF
# ============================================================

@reports_bp.route(
    "/reports/download/pdf",
    methods=["POST"]
)
def download_pdf():

    try:

        # ----------------------------------------------------
        # Request data
        # ----------------------------------------------------

        data = request.get_json()


        if not data:

            return jsonify({
                "error": "No report data received."
            }), 400


        report = data.get("report")

        language = data.get(
            "language",
            "English"
        )


        filename = data.get(
            "filename",
            "medical_report.pdf"
        )


        if not report:

            return jsonify({
                "error": "Report data is missing."
            }), 400


        # ----------------------------------------------------
        # Translate if Hindi
        # ----------------------------------------------------

        if language.lower() == "hindi":

            report = translate_report(
                report=report,
                language="Hindi"
            )


        # ----------------------------------------------------
        # Import ReportLab
        # ----------------------------------------------------

        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER
        from reportlab.platypus import (
            SimpleDocTemplate,
            Paragraph,
            Spacer,
            PageBreak
        )
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont


        # ----------------------------------------------------
        # Find Unicode font
        # ----------------------------------------------------

        font_path = _get_pdf_font()


        if not font_path:

            return jsonify({
                "error": (
                    "Hindi PDF font was not found. "
                    "Please install Nirmala UI or "
                    "Noto Sans Devanagari."
                )
            }), 500


        # ----------------------------------------------------
        # Register font
        # ----------------------------------------------------

        try:

            pdfmetrics.registerFont(
                TTFont(
                    "MedicalUnicode",
                    font_path
                )
            )

        except Exception:

            # Font may already be registered
            pass


        # ----------------------------------------------------
        # PDF memory buffer
        # ----------------------------------------------------

        pdf_buffer = BytesIO()


        document = SimpleDocTemplate(
            pdf_buffer,
            pagesize=A4,
            rightMargin=45,
            leftMargin=45,
            topMargin=45,
            bottomMargin=45
        )


        # ----------------------------------------------------
        # Styles
        # ----------------------------------------------------

        styles = getSampleStyleSheet()


        title_style = ParagraphStyle(
            "MedicalTitle",
            parent=styles["Title"],
            fontName="MedicalUnicode",
            fontSize=20,
            leading=26,
            alignment=TA_CENTER,
            spaceAfter=20
        )


        section_style = ParagraphStyle(
            "MedicalSection",
            parent=styles["Heading2"],
            fontName="MedicalUnicode",
            fontSize=13,
            leading=18,
            spaceBefore=12,
            spaceAfter=8
        )


        body_style = ParagraphStyle(
            "MedicalBody",
            parent=styles["BodyText"],
            fontName="MedicalUnicode",
            fontSize=10,
            leading=15,
            spaceAfter=7
        )


        # ----------------------------------------------------
        # Build PDF
        # ----------------------------------------------------

        story = []


        title = (
            "चिकित्सा रिपोर्ट विश्लेषण"
            if language.lower() == "hindi"
            else "Medical Report Analysis"
        )


        story.append(
            Paragraph(
                title,
                title_style
            )
        )


        story.append(
            Spacer(1, 10)
        )


        rows = _flatten_report(report)


        current_section = None


        for key, value in rows:

            # ----------------------------------------------
            # Detect top-level section
            # ----------------------------------------------

            section = key.split(" → ")[0]


            if section != current_section:

                current_section = section


                story.append(
                    Paragraph(
                        section.replace(
                            "_",
                            " "
                        ).title(),
                        section_style
                    )
                )


            # ----------------------------------------------
            # Content
            # ----------------------------------------------

            clean_key = key.replace(
                "_",
                " "
            )


            text = (
                f"<b>{clean_key}</b>: "
                f"{value}"
            )


            story.append(
                Paragraph(
                    text,
                    body_style
                )
            )


        # ----------------------------------------------------
        # Footer disclaimer
        # ----------------------------------------------------

        story.append(
            Spacer(1, 20)
        )


        disclaimer = (
            "यह रिपोर्ट केवल सूचनात्मक उद्देश्यों के लिए है "
            "और पेशेवर चिकित्सा सलाह का विकल्प नहीं है।"
            if language.lower() == "hindi"
            else
            "This report is provided for informational "
            "purposes only and does not replace "
            "professional medical advice."
        )


        story.append(
            Paragraph(
                disclaimer,
                body_style
            )
        )


        document.build(story)


        pdf_buffer.seek(0)


        # ----------------------------------------------------
        # Filename
        # ----------------------------------------------------

        if language.lower() == "hindi":

            download_name = "medical_report_hindi.pdf"

        else:

            download_name = "medical_report_english.pdf"


        # ----------------------------------------------------
        # Return PDF
        # ----------------------------------------------------

        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=download_name
        )


    except Exception as error:

        print("----------------------------------------")
        print("PDF DOWNLOAD ERROR")
        print(type(error).__name__)
        print(error)
        print("----------------------------------------")


        return jsonify({
            "error": f"Unable to generate PDF: {str(error)}"
        }), 500


# ============================================================
# DOWNLOAD DOCX
# ============================================================

@reports_bp.route(
    "/reports/download/docx",
    methods=["POST"]
)
def download_docx():

    try:

        # ----------------------------------------------------
        # Request data
        # ----------------------------------------------------

        data = request.get_json()


        if not data:

            return jsonify({
                "error": "No report data received."
            }), 400


        report = data.get("report")

        language = data.get(
            "language",
            "English"
        )


        if not report:

            return jsonify({
                "error": "Report data is missing."
            }), 400


        # ----------------------------------------------------
        # Translate Hindi
        # ----------------------------------------------------

        if language.lower() == "hindi":

            report = translate_report(
                report=report,
                language="Hindi"
            )


        # ----------------------------------------------------
        # Import DOCX
        # ----------------------------------------------------

        from docx import Document
        from docx.shared import Pt


        document = Document()


        # ----------------------------------------------------
        # Title
        # ----------------------------------------------------

        title = (
            "चिकित्सा रिपोर्ट विश्लेषण"
            if language.lower() == "hindi"
            else "Medical Report Analysis"
        )


        heading = document.add_heading(
            title,
            level=0
        )


        # ----------------------------------------------------
        # Report content
        # ----------------------------------------------------

        rows = _flatten_report(report)


        current_section = None


        for key, value in rows:

            section = key.split(
                " → "
            )[0]


            if section != current_section:

                current_section = section


                document.add_heading(
                    section.replace(
                        "_",
                        " "
                    ).title(),
                    level=1
                )


            paragraph = document.add_paragraph()


            run = paragraph.add_run(
                f"{key.replace('_', ' ')}: "
            )


            run.bold = True


            paragraph.add_run(
                str(value)
            )


        # ----------------------------------------------------
        # Disclaimer
        # ----------------------------------------------------

        document.add_paragraph()


        disclaimer = (
            "यह रिपोर्ट केवल सूचनात्मक उद्देश्यों के लिए है "
            "और पेशेवर चिकित्सा सलाह का विकल्प नहीं है।"
            if language.lower() == "hindi"
            else
            "This report is provided for informational "
            "purposes only and does not replace "
            "professional medical advice."
        )


        document.add_paragraph(
            disclaimer
        )


        # ----------------------------------------------------
        # Save to memory
        # ----------------------------------------------------

        docx_buffer = BytesIO()


        document.save(
            docx_buffer
        )


        docx_buffer.seek(0)


        # ----------------------------------------------------
        # Filename
        # ----------------------------------------------------

        if language.lower() == "hindi":

            download_name = (
                "medical_report_hindi.docx"
            )

        else:

            download_name = (
                "medical_report_english.docx"
            )


        # ----------------------------------------------------
        # Return DOCX
        # ----------------------------------------------------

        return send_file(
            docx_buffer,
            mimetype=(
                "application/vnd.openxmlformats-"
                "officedocument.wordprocessingml.document"
            ),
            as_attachment=True,
            download_name=download_name
        )


    except Exception as error:

        print("----------------------------------------")
        print("DOCX DOWNLOAD ERROR")
        print(type(error).__name__)
        print(error)
        print("----------------------------------------")


        return jsonify({
            "error": f"Unable to generate DOCX: {str(error)}"
        }), 500