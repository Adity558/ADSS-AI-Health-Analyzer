from io import BytesIO
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)

from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH


# ============================================================
# COMMON HELPERS
# ============================================================

def safe(value: Any) -> str:

    if value is None:
        return ""

    if isinstance(value, bool):
        return str(value)

    return str(value)


def add_list_items_pdf(
    story,
    items,
    style
):

    if not items:
        return

    for item in items:

        story.append(
            Paragraph(
                f"• {safe(item)}",
                style
            )
        )

        story.append(
            Spacer(1, 4)
        )


def add_list_items_docx(
    document,
    items
):

    if not items:
        return

    for item in items:

        paragraph = document.add_paragraph(
            style="List Bullet"
        )

        paragraph.add_run(
            safe(item)
        )


# ============================================================
# PDF
# ============================================================

def generate_pdf(
    report: dict,
    filename: str = "medical_report.pdf",
    language: str = "English"
) -> BytesIO:

    output = BytesIO()

    document = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=24,
        leading=30,
        alignment=TA_CENTER,
        spaceAfter=15,
    )

    heading_style = ParagraphStyle(
        "Heading",
        parent=styles["Heading2"],
        fontSize=17,
        leading=22,
        spaceBefore=12,
        spaceAfter=10,
    )

    subheading_style = ParagraphStyle(
        "SubHeading",
        parent=styles["Heading3"],
        fontSize=12,
        leading=16,
        spaceBefore=8,
        spaceAfter=6,
    )

    body_style = ParagraphStyle(
        "Body",
        parent=styles["BodyText"],
        fontSize=10,
        leading=15,
        spaceAfter=6,
    )

    small_style = ParagraphStyle(
        "Small",
        parent=styles["BodyText"],
        fontSize=8,
        leading=12,
    )

    story = []

    # ========================================================
    # TITLE
    # ========================================================

    story.append(
        Paragraph(
            "Health Analyzer",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Medical Report Analysis",
            heading_style
        )
    )

    story.append(
        Paragraph(
            f"Language: {safe(language)}",
            body_style
        )
    )

    story.append(
        Spacer(1, 8)
    )


    # ========================================================
    # AI ANALYSIS
    # ========================================================

    ai = report.get(
        "ai_analysis",
        {}
    )

    story.append(
        Paragraph(
            "AI Analysis",
            heading_style
        )
    )

    if ai.get("summary"):

        story.append(
            Paragraph(
                safe(ai["summary"]),
                body_style
            )
        )


    if ai.get("observations"):

        story.append(
            Paragraph(
                "Observations",
                subheading_style
            )
        )

        add_list_items_pdf(
            story,
            ai["observations"],
            body_style
        )


    if ai.get("relevant_topics"):

        story.append(
            Paragraph(
                "Relevant Topics",
                subheading_style
            )
        )

        add_list_items_pdf(
            story,
            ai["relevant_topics"],
            body_style
        )


    if ai.get("follow_up_points"):

        story.append(
            Paragraph(
                "Follow-up Points",
                subheading_style
            )
        )

        add_list_items_pdf(
            story,
            ai["follow_up_points"],
            body_style
        )


    if ai.get("safety_flags"):

        story.append(
            Paragraph(
                "Safety Flags",
                subheading_style
            )
        )

        add_list_items_pdf(
            story,
            ai["safety_flags"],
            body_style
        )


    # ========================================================
    # STRUCTURED ANALYSIS
    # ========================================================

    analysis = report.get(
        "analysis",
        {}
    )

    if analysis:

        story.append(
            Paragraph(
                "Report Findings",
                heading_style
            )
        )


        # ----------------------------------------------------
        # ADSS
        # ----------------------------------------------------

        adss = analysis.get(
            "adss",
            {}
        )

        if adss:

            story.append(
                Paragraph(
                    "ADSS Scores",
                    subheading_style
                )
            )

            table_data = [
                [
                    "Assessment",
                    "Score",
                    "Severity"
                ]
            ]

            for key, label in [
                ("anxiety", "Anxiety"),
                ("depression", "Depression"),
                ("stress", "Stress"),
            ]:

                item = adss.get(key)

                if item:

                    table_data.append(
                        [
                            label,
                            safe(
                                item.get("score")
                            ),
                            safe(
                                item.get("severity")
                            )
                        ]
                    )


            table = Table(
                table_data,
                colWidths=[
                    55 * mm,
                    35 * mm,
                    55 * mm
                ]
            )

            table.setStyle(
                TableStyle(
                    [
                        (
                            "BACKGROUND",
                            (0, 0),
                            (-1, 0),
                            colors.HexColor(
                                "#2563eb"
                            )
                        ),
                        (
                            "TEXTCOLOR",
                            (0, 0),
                            (-1, 0),
                            colors.white
                        ),
                        (
                            "FONTNAME",
                            (0, 0),
                            (-1, 0),
                            "Helvetica-Bold"
                        ),
                        (
                            "GRID",
                            (0, 0),
                            (-1, -1),
                            0.5,
                            colors.grey
                        ),
                        (
                            "PADDING",
                            (0, 0),
                            (-1, -1),
                            7
                        ),
                    ]
                )
            )

            story.append(table)

            story.append(
                Spacer(1, 12)
            )


        # ----------------------------------------------------
        # SYMPTOMS
        # ----------------------------------------------------

        if analysis.get("symptoms"):

            story.append(
                Paragraph(
                    "Symptoms",
                    subheading_style
                )
            )

            add_list_items_pdf(
                story,
                analysis["symptoms"],
                body_style
            )


        # ----------------------------------------------------
        # FINDINGS
        # ----------------------------------------------------

        if analysis.get("findings"):

            story.append(
                Paragraph(
                    "Clinical Findings",
                    subheading_style
                )
            )

            add_list_items_pdf(
                story,
                analysis["findings"],
                body_style
            )


        # ----------------------------------------------------
        # DOCTOR ADVICE
        # ----------------------------------------------------

        if analysis.get("doctor_advice"):

            story.append(
                Paragraph(
                    "Doctor's Advice",
                    subheading_style
                )
            )

            add_list_items_pdf(
                story,
                analysis["doctor_advice"],
                body_style
            )


        # ----------------------------------------------------
        # FOLLOW UP
        # ----------------------------------------------------

        if analysis.get("follow_up"):

            story.append(
                Paragraph(
                    "Follow-up",
                    subheading_style
                )
            )

            story.append(
                Paragraph(
                    safe(
                        analysis["follow_up"]
                    ),
                    body_style
                )
            )


        # ----------------------------------------------------
        # OTHER ISSUES
        # ----------------------------------------------------

        if analysis.get("other_issues"):

            story.append(
                Paragraph(
                    "Other Issues",
                    subheading_style
                )
            )

            add_list_items_pdf(
                story,
                analysis["other_issues"],
                body_style
            )


    # ========================================================
    # MEDICAL EVIDENCE
    # ========================================================

    evidence_data = report.get(
        "evidence_synthesis",
        {}
    )

    evidence_results = evidence_data.get(
        "results",
        []
    )

    story.append(
        PageBreak()
    )

    story.append(
        Paragraph(
            "Medical Evidence",
            heading_style
        )
    )


    if evidence_results:

        for index, item in enumerate(
            evidence_results,
            start=1
        ):

            story.append(
                Paragraph(
                    f"Evidence {index}",
                    subheading_style
                )
            )


            if item.get("topic"):

                story.append(
                    Paragraph(
                        f"<b>Topic:</b> "
                        f"{safe(item['topic'])}",
                        body_style
                    )
                )


            if item.get("article_title"):

                story.append(
                    Paragraph(
                        f"<b>Article:</b> "
                        f"{safe(item['article_title'])}",
                        body_style
                    )
                )


            if item.get("study_type"):

                story.append(
                    Paragraph(
                        f"<b>Study Type:</b> "
                        f"{safe(item['study_type'])}",
                        body_style
                    )
                )


            if item.get("source"):

                story.append(
                    Paragraph(
                        f"<b>Source:</b> "
                        f"{safe(item['source'])}",
                        body_style
                    )
                )


            if item.get("relationship"):

                story.append(
                    Paragraph(
                        f"<b>Relationship:</b> "
                        f"{safe(item['relationship'])}",
                        body_style
                    )
                )


            if item.get("report_context"):

                story.append(
                    Paragraph(
                        "<b>Report Context</b>",
                        subheading_style
                    )
                )

                story.append(
                    Paragraph(
                        safe(
                            item["report_context"]
                        ),
                        body_style
                    )
                )


            if item.get(
                "evidence_interpretation"
            ):

                story.append(
                    Paragraph(
                        "<b>Research Evidence</b>",
                        subheading_style
                    )
                )

                story.append(
                    Paragraph(
                        safe(
                            item[
                                "evidence_interpretation"
                            ]
                        ),
                        body_style
                    )
                )


            if item.get("article_url"):

                story.append(
                    Paragraph(
                        f"<b>Article URL:</b> "
                        f"{safe(item['article_url'])}",
                        small_style
                    )
                )


            story.append(
                Spacer(1, 12)
            )

    else:

        story.append(
            Paragraph(
                "No medical evidence was retrieved.",
                body_style
            )
        )


    # ========================================================
    # DISCLAIMER
    # ========================================================

    story.append(
        Spacer(1, 20)
    )

    story.append(
        Paragraph(
            "Disclaimer: This report is for "
            "informational purposes only and does "
            "not replace professional medical advice.",
            small_style
        )
    )


    document.build(story)

    output.seek(0)

    return output


# ============================================================
# DOCX
# ============================================================

def generate_docx(
    report: dict,
    filename: str = "medical_report.docx",
    language: str = "English"
) -> BytesIO:

    output = BytesIO()

    document = Document()


    # ========================================================
    # TITLE
    # ========================================================

    title = document.add_heading(
        "Health Analyzer",
        level=0
    )

    title.alignment = WD_ALIGN_PARAGRAPH.CENTER


    subtitle = document.add_paragraph(
        "Medical Report Analysis"
    )

    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER


    document.add_paragraph(
        f"Language: {language}"
    )


    # ========================================================
    # AI ANALYSIS
    # ========================================================

    ai = report.get(
        "ai_analysis",
        {}
    )

    document.add_heading(
        "AI Analysis",
        level=1
    )


    if ai.get("summary"):

        document.add_paragraph(
            safe(ai["summary"])
        )


    if ai.get("observations"):

        document.add_heading(
            "Observations",
            level=2
        )

        add_list_items_docx(
            document,
            ai["observations"]
        )


    if ai.get("relevant_topics"):

        document.add_heading(
            "Relevant Topics",
            level=2
        )

        add_list_items_docx(
            document,
            ai["relevant_topics"]
        )


    if ai.get("follow_up_points"):

        document.add_heading(
            "Follow-up Points",
            level=2
        )

        add_list_items_docx(
            document,
            ai["follow_up_points"]
        )


    if ai.get("safety_flags"):

        document.add_heading(
            "Safety Flags",
            level=2
        )

        add_list_items_docx(
            document,
            ai["safety_flags"]
        )


    # ========================================================
    # ANALYSIS
    # ========================================================

    analysis = report.get(
        "analysis",
        {}
    )

    if analysis:

        document.add_heading(
            "Report Findings",
            level=1
        )


        # ----------------------------------------------------
        # ADSS
        # ----------------------------------------------------

        adss = analysis.get(
            "adss",
            {}
        )

        if adss:

            document.add_heading(
                "ADSS Scores",
                level=2
            )

            table = document.add_table(
                rows=1,
                cols=3
            )

            table.style = "Table Grid"

            headers = [
                "Assessment",
                "Score",
                "Severity"
            ]

            for index, header in enumerate(
                headers
            ):

                table.rows[0].cells[
                    index
                ].text = header


            for key, label in [
                ("anxiety", "Anxiety"),
                ("depression", "Depression"),
                ("stress", "Stress"),
            ]:

                item = adss.get(key)

                if not item:
                    continue

                row = table.add_row().cells

                row[0].text = label

                row[1].text = safe(
                    item.get("score")
                )

                row[2].text = safe(
                    item.get("severity")
                )


        # ----------------------------------------------------
        # SYMPTOMS
        # ----------------------------------------------------

        if analysis.get("symptoms"):

            document.add_heading(
                "Symptoms",
                level=2
            )

            add_list_items_docx(
                document,
                analysis["symptoms"]
            )


        # ----------------------------------------------------
        # FINDINGS
        # ----------------------------------------------------

        if analysis.get("findings"):

            document.add_heading(
                "Clinical Findings",
                level=2
            )

            add_list_items_docx(
                document,
                analysis["findings"]
            )


        # ----------------------------------------------------
        # DOCTOR ADVICE
        # ----------------------------------------------------

        if analysis.get("doctor_advice"):

            document.add_heading(
                "Doctor's Advice",
                level=2
            )

            add_list_items_docx(
                document,
                analysis["doctor_advice"]
            )


        # ----------------------------------------------------
        # FOLLOW UP
        # ----------------------------------------------------

        if analysis.get("follow_up"):

            document.add_heading(
                "Follow-up",
                level=2
            )

            document.add_paragraph(
                safe(
                    analysis["follow_up"]
                )
            )


        # ----------------------------------------------------
        # OTHER ISSUES
        # ----------------------------------------------------

        if analysis.get("other_issues"):

            document.add_heading(
                "Other Issues",
                level=2
            )

            add_list_items_docx(
                document,
                analysis["other_issues"]
            )


    # ========================================================
    # MEDICAL EVIDENCE
    # ========================================================

    evidence_data = report.get(
        "evidence_synthesis",
        {}
    )

    evidence_results = evidence_data.get(
        "results",
        []
    )

    document.add_page_break()

    document.add_heading(
        "Medical Evidence",
        level=1
    )


    if evidence_results:

        for index, item in enumerate(
            evidence_results,
            start=1
        ):

            document.add_heading(
                f"Evidence {index}",
                level=2
            )


            if item.get("topic"):

                document.add_paragraph(
                    f"Topic: "
                    f"{safe(item['topic'])}"
                )


            if item.get("article_title"):

                document.add_paragraph(
                    f"Article: "
                    f"{safe(item['article_title'])}"
                )


            if item.get("study_type"):

                document.add_paragraph(
                    f"Study Type: "
                    f"{safe(item['study_type'])}"
                )


            if item.get("source"):

                document.add_paragraph(
                    f"Source: "
                    f"{safe(item['source'])}"
                )


            if item.get("relationship"):

                document.add_paragraph(
                    f"Relationship: "
                    f"{safe(item['relationship'])}"
                )


            if item.get("report_context"):

                document.add_heading(
                    "Report Context",
                    level=3
                )

                document.add_paragraph(
                    safe(
                        item["report_context"]
                    )
                )


            if item.get(
                "evidence_interpretation"
            ):

                document.add_heading(
                    "Research Evidence",
                    level=3
                )

                document.add_paragraph(
                    safe(
                        item[
                            "evidence_interpretation"
                        ]
                    )
                )


            if item.get("article_url"):

                document.add_paragraph(
                    f"Article URL: "
                    f"{safe(item['article_url'])}"
                )


    else:

        document.add_paragraph(
            "No medical evidence was retrieved."
        )


    # ========================================================
    # DISCLAIMER
    # ========================================================

    document.add_paragraph()

    document.add_paragraph(
        "Disclaimer: This report is for "
        "informational purposes only and does "
        "not replace professional medical advice."
    )


    document.save(output)

    output.seek(0)

    return output