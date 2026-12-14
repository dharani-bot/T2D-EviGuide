from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape
import re
import os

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
    HRFlowable,
    KeepTogether,
)

# ============================================================
# T2D-EviGuide STANDARDIZED PDF THEME
# ============================================================

NAVY = colors.HexColor("#17365D")
BLUE = colors.HexColor("#1769AA")
PALE_BLUE = colors.HexColor("#EAF2F8")
LIGHT_BLUE = colors.HexColor("#DCEAF8")
TEXT = colors.HexColor("#263B53")
MUTED = colors.HexColor("#596B7D")
GRID = colors.HexColor("#C7D4E0")
PALE_GREY = colors.HexColor("#F5F8FB")
WHITE = colors.white


# ============================================================
# UNICODE FONT REGISTRATION
# ============================================================

def _register_unicode_font():

    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    candidates = [
        os.path.join(
            os.path.dirname(__file__),
            "fonts",
            "DejaVuSans.ttf"
        ),
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]

    bold_candidates = [
        os.path.join(
            os.path.dirname(__file__),
            "fonts",
            "DejaVuSans-Bold.ttf"
        ),
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\calibrib.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    ]

    regular_path = next(
        (p for p in candidates if os.path.isfile(p)),
        None
    )

    bold_path = next(
        (p for p in bold_candidates if os.path.isfile(p)),
        None
    )

    if regular_path:

        try:

            pdfmetrics.registerFont(
                TTFont("T2DUnicode", regular_path)
            )

            if bold_path:

                pdfmetrics.registerFont(
                    TTFont("T2DUnicode-Bold", bold_path)
                )

                pdfmetrics.registerFontFamily(
                    "T2DUnicode",
                    normal="T2DUnicode",
                    bold="T2DUnicode-Bold",
                    italic="T2DUnicode",
                    boldItalic="T2DUnicode-Bold",
                )

            return (
                "T2DUnicode",
                "T2DUnicode-Bold" if bold_path else "T2DUnicode"
            )

        except Exception:
            pass

    return "Helvetica", "Helvetica-Bold"


# ============================================================
# TEXT CLEANING
# ============================================================

def _clean_text(value):

    text = str(value or "")

    replacements = {
        "\u00a0": " ",
        "\u2013": "-",
        "\u2014": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "-",
        "\u2265": ">=",
        "\u2264": "<=",
        "\u00b2": "2",
        "\u00b0": " degrees",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = text.replace("â‰¥", ">=")
    text = text.replace("â‰¤", "<=")

    return text


# ============================================================
# PDF STYLES
# ============================================================

def _styles():

    regular_font, bold_font = _register_unicode_font()

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="T2DTitle",
        parent=styles["Title"],
        fontName=bold_font,
        fontSize=20,
        leading=25,
        textColor=NAVY,
        alignment=TA_CENTER,
        spaceAfter=4,
    ))

    styles.add(ParagraphStyle(
        name="T2DSubtitle",
        parent=styles["Normal"],
        fontName=regular_font,
        fontSize=10,
        leading=14,
        textColor=MUTED,
        alignment=TA_CENTER,
        spaceAfter=8,
    ))

    styles.add(ParagraphStyle(
        name="T2DSection",
        parent=styles["Heading2"],
        fontName=bold_font,
        fontSize=11,
        leading=15,
        textColor=BLUE,
        spaceBefore=11,
        spaceAfter=6,
        keepWithNext=True,
    ))

    styles.add(ParagraphStyle(
        name="T2DSubsection",
        parent=styles["Heading3"],
        fontName=bold_font,
        fontSize=9,
        leading=12,
        textColor=NAVY,
        spaceBefore=7,
        spaceAfter=4,
        keepWithNext=True,
    ))

    styles.add(ParagraphStyle(
        name="T2DBody",
        parent=styles["BodyText"],
        fontName=regular_font,
        fontSize=8.6,
        leading=12.2,
        textColor=TEXT,
        spaceAfter=5,
        splitLongWords=1,
    ))

    styles.add(ParagraphStyle(
        name="T2DSmall",
        parent=styles["BodyText"],
        fontName=regular_font,
        fontSize=7.5,
        leading=10,
        textColor=MUTED,
        spaceAfter=3,
    ))

    styles.add(ParagraphStyle(
        name="T2DTableHeader",
        parent=styles["BodyText"],
        fontName=bold_font,
        fontSize=7.8,
        leading=10,
        textColor=NAVY,
    ))

    styles.add(ParagraphStyle(
        name="T2DTableCell",
        parent=styles["BodyText"],
        fontName=regular_font,
        fontSize=7.7,
        leading=10,
        textColor=TEXT,
        spaceAfter=0,
        wordWrap="CJK",
    ))

    styles.add(ParagraphStyle(
        name="T2DBullet",
        parent=styles["BodyText"],
        fontName=regular_font,
        fontSize=8.6,
        leading=12,
        textColor=TEXT,
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=3,
    ))

    styles.add(ParagraphStyle(
        name="T2DCallout",
        parent=styles["BodyText"],
        fontName=regular_font,
        fontSize=8,
        leading=11,
        textColor=TEXT,
        backColor=PALE_BLUE,
        borderColor=LIGHT_BLUE,
        borderWidth=0.5,
        borderPadding=7,
        spaceBefore=4,
        spaceAfter=7,
    ))

    return styles, regular_font, bold_font


# ============================================================
# MARKDOWN INLINE FORMATTING
# ============================================================

def _inline_markup(text):

    text = _clean_text(text)

    parts = re.split(r"(\*\*.*?\*\*)", text)

    rendered = []

    for part in parts:

        if (
            part.startswith("**")
            and part.endswith("**")
            and len(part) >= 4
        ):

            rendered.append(
                "<b>" + escape(part[2:-2]) + "</b>"
            )

        else:

            rendered.append(escape(part))

    return "".join(rendered).replace("\n", "<br/>")


# ============================================================
# PATIENT SUMMARY PARSING
# UPDATED: MULTILINE TEXT HANDLING
# ============================================================

def _parse_patient_summary(summary):

    groups = []

    current_title = "PATIENT INFORMATION"
    current_rows = []

    known_titles = {
        "PATIENT & DEMOGRAPHIC INFORMATION",
        "ANTHROPOMETRIC MEASUREMENTS",
        "LABORATORY MEASUREMENTS",
        "VITAL SIGNS",
        "PHYSICAL ACTIVITY & LIFESTYLE",
        "DIETARY INFORMATION",
        "MEDICAL HISTORY",
        "MEDICATION INFORMATION",
        "ADDITIONAL CLINICAL INFORMATION",
    }

    def flush():

        nonlocal current_rows

        if current_rows:
            groups.append((current_title, current_rows))
            current_rows = []

    for raw_line in str(summary or "").splitlines():

        line = _clean_text(raw_line).strip()

        if not line:
            continue

        normalized = line.upper()

        # Start a new group when a recognized section heading appears.
        if normalized in known_titles:

            flush()

            current_title = line.title()

            continue

        # Support standalone headings such as "Clinical Notes:".
        if (
            line.endswith(":")
            and len(line) < 90
            and not current_rows
        ):

            current_title = line[:-1].title()

            continue

        if ":" in line:

            label, value = line.split(":", 1)

            current_rows.append(
                (
                    label.strip(),
                    value.strip() or "Not provided"
                )
            )

        else:

            # Join wrapped/multiline text to the preceding field.
            # This prevents repeated generic information rows.
            if current_rows:

                previous_label, previous_value = current_rows[-1]

                current_rows[-1] = (
                    previous_label,
                    (previous_value + " " + line).strip()
                )

            else:

                current_rows.append(
                    ("Additional information", line)
                )

    flush()

    return groups


# ============================================================
# PATIENT INFORMATION TABLES
# ============================================================

def _make_patient_tables(summary, styles):

    story = []

    groups = _parse_patient_summary(summary)

    if not groups:

        story.append(Paragraph(
            "Patient information was not supplied for this report.",
            styles["T2DBody"],
        ))

        return story

    available_width = A4[0] - (36 * mm)

    label_width = 55 * mm

    value_width = available_width - label_width

    for group_title, rows in groups:

        story.append(Paragraph(
            escape(group_title),
            styles["T2DSubsection"],
        ))

        table_data = [[
            Paragraph(
                "Parameter",
                styles["T2DTableHeader"]
            ),
            Paragraph(
                "Recorded information",
                styles["T2DTableHeader"]
            ),
        ]]

        for label, value in rows:

            table_data.append([
                Paragraph(
                    escape(_clean_text(label)),
                    styles["T2DTableCell"]
                ),
                Paragraph(
                    escape(_clean_text(value)),
                    styles["T2DTableCell"]
                ),
            ])

        table = Table(
            table_data,
            colWidths=[
                label_width,
                value_width
            ],
            repeatRows=1,
            hAlign="LEFT",
        )

        table.setStyle(TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                LIGHT_BLUE
            ),
            (
                "ROWBACKGROUNDS",
                (0, 1),
                (-1, -1),
                [WHITE, PALE_GREY]
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.35,
                GRID
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "TOP"
            ),
            (
                "LEFTPADDING",
                (0, 0),
                (-1, -1),
                6
            ),
            (
                "RIGHTPADDING",
                (0, 0),
                (-1, -1),
                6
            ),
            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                4
            ),
            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                4
            ),
        ]))

        story.append(table)

        story.append(Spacer(1, 5))

    return story


# ============================================================
# AI ASSESSMENT MARKDOWN RENDERING
# UPDATED: DUPLICATE PATIENT SUMMARY HANDLING
# ============================================================

def _render_assessment(assessment_text, styles):

    story = []

    lines = str(assessment_text or "").splitlines()

    in_patient_summary = False

    for raw_line in lines:

        line = _clean_text(raw_line).strip()

        if not line:
            continue

        # Detect Markdown headings.
        heading_match = re.match(
            r"^(#{1,6})\s*(.+)$",
            line
        )

        # Detect numbered headings.
        numbered_heading = re.match(
            r"^(\d{1,2})[.)]\s+(.+)$",
            line
        )

        if heading_match or numbered_heading:

            heading_text = (
                heading_match.group(2).strip()
                if heading_match
                else numbered_heading.group(2).strip()
            )

            # Remove trailing Markdown heading symbols.
            heading_text = re.sub(
                r"\s*#+\s*$",
                "",
                heading_text
            ).strip()

            # Normalize numbering and optional trailing bracketed text.
            normalized_heading = re.sub(
                r"^\d{1,2}[.)]\s*",
                "",
                heading_text
            ).strip()

            normalized_heading = re.sub(
                r"\s*\([^)]*\)\s*$",
                "",
                normalized_heading
            ).strip()

            # Identify the Patient Summary heading.
            in_patient_summary = (
                normalized_heading.lower() == "patient summary"
            )

            # Skip the duplicate AI-generated Patient Summary.
            if in_patient_summary:
                continue

            # Display all other assessment headings.
            story.append(Paragraph(
                _inline_markup(heading_text),
                styles["T2DSection"],
            ))

            continue

        # Skip all content under Patient Summary until the next heading.
        if in_patient_summary:
            continue

        # Render bullet points.
        if line.startswith(("- ", "* ", "• ")):

            content = line[2:].strip()

            story.append(Paragraph(
                "&#8226; " + _inline_markup(content),
                styles["T2DBullet"],
            ))

        # Render numbered list items.
        elif re.match(r"^\d+\.\s+", line):

            story.append(Paragraph(
                _inline_markup(line),
                styles["T2DBullet"],
            ))

        # Render normal paragraph text.
        else:

            story.append(Paragraph(
                _inline_markup(line),
                styles["T2DBody"],
            ))

    return story


# ============================================================
# REMOVE DUPLICATE EVIDENCE REFERENCES
# ============================================================

def _unique_evidence(evidence):

    if not isinstance(evidence, list):
        return []

    unique = []

    seen = set()

    for index, item in enumerate(evidence, start=1):

        if not isinstance(item, dict):
            continue

        article_id = str(
            item.get("article_id") or ""
        ).strip()

        title = str(
            item.get("title") or ""
        ).strip()

        key = (
            article_id.lower()
            if article_id
            else title.lower()
        )

        if not key:
            key = f"entry-{index}"

        if key in seen:
            continue

        seen.add(key)

        unique.append(item)

    return unique


# ============================================================
# PAGE HEADER AND FOOTER
# ============================================================

def _page_decorations(canvas, document, regular_font):

    canvas.saveState()

    width, height = A4

    canvas.setStrokeColor(GRID)

    canvas.setLineWidth(0.5)

    canvas.line(
        18 * mm,
        height - 13 * mm,
        width - 18 * mm,
        height - 13 * mm,
    )

    canvas.setFont(regular_font, 7)

    canvas.setFillColor(MUTED)

    canvas.drawString(
        18 * mm,
        height - 10 * mm,
        "T2D-EviGuide | Clinical Assessment Report"
    )

    canvas.line(
        18 * mm,
        14 * mm,
        width - 18 * mm,
        14 * mm,
    )

    canvas.setFont(regular_font, 7)

    canvas.drawString(
        18 * mm,
        9 * mm,
        "Research prototype - requires qualified human review"
    )

    canvas.drawRightString(
        width - 18 * mm,
        9 * mm,
        f"Page {document.page}"
    )

    canvas.restoreState()


# ============================================================
# MAIN PDF GENERATOR
# ============================================================

def generate_assessment_pdf(
    assessment_text,
    patient_summary=None,
    evidence=None,
    guardrail_status="NOT AVAILABLE",
    verification=None,
    article_selection_rationale=None,
):

    """
    Generate a standardized T2D-EviGuide PDF.

    The first five parameters retain compatibility with the
    existing app_dashboard_draft.py integration.

    The optional article_selection_rationale parameter can
    carry article-specific rationale in a later project phase.
    """

    buffer = BytesIO()

    styles, regular_font, bold_font = _styles()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        title="T2D-EviGuide Clinical Assessment Report",
        author="T2D-EviGuide Research Prototype",
        subject=(
            "Evidence-grounded early Type 2 Diabetes "
            "risk assessment"
        ),
        pageCompression=1,
    )

    story = []

    # --------------------------------------------------------
    # REPORT TITLE
    # --------------------------------------------------------

    story.append(Spacer(1, 5 * mm))

    story.append(Paragraph(
        "T2D-EviGuide",
        styles["T2DTitle"],
    ))

    story.append(Paragraph(
        "Early Risk Assessment of Type 2 Diabetes",
        styles["T2DSubtitle"],
    ))

    report_date = datetime.now().strftime(
        "%d %B %Y, %I:%M %p"
    )

    metadata = Table(
        [[
            Paragraph(
                "<b>Report type</b><br/>Clinical research assessment",
                styles["T2DTableCell"]
            ),
            Paragraph(
                f"<b>Generated</b><br/>{escape(report_date)}",
                styles["T2DTableCell"]
            ),
            Paragraph(
                "<b>System status</b><br/>Research prototype",
                styles["T2DTableCell"]
            ),
        ]],
        colWidths=[
            55 * mm,
            55 * mm,
            55 * mm
        ],
    )

    metadata.setStyle(TableStyle([
        (
            "BACKGROUND",
            (0, 0),
            (-1, -1),
            PALE_BLUE
        ),
        (
            "BOX",
            (0, 0),
            (-1, -1),
            0.6,
            LIGHT_BLUE
        ),
        (
            "INNERGRID",
            (0, 0),
            (-1, -1),
            0.4,
            LIGHT_BLUE
        ),
        (
            "VALIGN",
            (0, 0),
            (-1, -1),
            "TOP"
        ),
        (
            "LEFTPADDING",
            (0, 0),
            (-1, -1),
            7
        ),
        (
            "RIGHTPADDING",
            (0, 0),
            (-1, -1),
            7
        ),
        (
            "TOPPADDING",
            (0, 0),
            (-1, -1),
            7
        ),
        (
            "BOTTOMPADDING",
            (0, 0),
            (-1, -1),
            7
        ),
    ]))

    story.append(metadata)

    story.append(Spacer(1, 7))

    # --------------------------------------------------------
    # 01. PATIENT SUMMARY
    # --------------------------------------------------------

    story.append(Paragraph(
        "01. Patient Summary",
        styles["T2DSection"],
    ))

    story.extend(
        _make_patient_tables(
            patient_summary,
            styles
        )
    )

    # --------------------------------------------------------
    # 02. AI CLINICAL ASSESSMENT
    # --------------------------------------------------------

    story.append(Paragraph(
        "02. AI Clinical Assessment",
        styles["T2DSection"],
    ))

    story.extend(
        _render_assessment(
            assessment_text,
            styles
        )
    )

    # --------------------------------------------------------
    # 03. CLINICAL SAFETY REVIEW
    # --------------------------------------------------------

    story.append(Paragraph(
        "Clinical Safety Review",
        styles["T2DSection"],
    ))

    safety_text = (
        "Automated heuristic status: <b>"
        + escape(_clean_text(guardrail_status))
        + "</b><br/>"
        "This automated status does not establish medical accuracy, "
        "clinical validation, or clinical clearance."
    )

    story.append(Paragraph(
        safety_text,
        styles["T2DCallout"],
    ))

    # --------------------------------------------------------
    # 04. EVIDENCE VERIFICATION
    # --------------------------------------------------------

    verification = (
        verification
        if isinstance(verification, dict)
        else {}
    )

    story.append(Paragraph(
        "Evidence Verification",
        styles["T2DSection"],
    ))

    verification_rows = [
        [
            Paragraph(
                "Verification detail",
                styles["T2DTableHeader"]
            ),
            Paragraph(
                "Result",
                styles["T2DTableHeader"]
            ),
        ],
        [
            Paragraph(
                "Status",
                styles["T2DTableCell"]
            ),
            Paragraph(
                escape(_clean_text(
                    verification.get(
                        "status",
                        "NOT AVAILABLE"
                    )
                )),
                styles["T2DTableCell"]
            ),
        ],
        [
            Paragraph(
                "References found",
                styles["T2DTableCell"]
            ),
            Paragraph(
                escape(str(
                    verification.get(
                        "total_references_found",
                        verification.get(
                            "evidence_references_found",
                            0
                        ),
                    )
                )),
                styles["T2DTableCell"]
            ),
        ],
        [
            Paragraph(
                "Verified references",
                styles["T2DTableCell"]
            ),
            Paragraph(
                escape(str(
                    verification.get(
                        "total_verified",
                        verification.get(
                            "verified_references",
                            0
                        ),
                    )
                )),
                styles["T2DTableCell"]
            ),
        ],
        [
            Paragraph(
                "References needing review",
                styles["T2DTableCell"]
            ),
            Paragraph(
                escape(str(
                    verification.get(
                        "total_unverified",
                        verification.get(
                            "unverified_references",
                            0
                        ),
                    )
                )),
                styles["T2DTableCell"]
            ),
        ],
    ]

    verification_table = Table(
        verification_rows,
        colWidths=[
            75 * mm,
            90 * mm
        ],
        repeatRows=1,
        hAlign="LEFT",
    )

    verification_table.setStyle(TableStyle([
        (
            "BACKGROUND",
            (0, 0),
            (-1, 0),
            LIGHT_BLUE
        ),
        (
            "ROWBACKGROUNDS",
            (0, 1),
            (-1, -1),
            [WHITE, PALE_GREY]
        ),
        (
            "GRID",
            (0, 0),
            (-1, -1),
            0.4,
            GRID
        ),
        (
            "VALIGN",
            (0, 0),
            (-1, -1),
            "TOP"
        ),
        (
            "LEFTPADDING",
            (0, 0),
            (-1, -1),
            7
        ),
        (
            "RIGHTPADDING",
            (0, 0),
            (-1, -1),
            7
        ),
        (
            "TOPPADDING",
            (0, 0),
            (-1, -1),
            5
        ),
        (
            "BOTTOMPADDING",
            (0, 0),
            (-1, -1),
            5
        ),
    ]))

    story.append(verification_table)

    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "Verification checks whether cited identifiers match "
        "retrieved evidence records. It does not independently "
        "establish that an article supports every clinical statement.",
        styles["T2DSmall"],
    ))

    # --------------------------------------------------------
    # 05. MEDICAL LITERATURE SELECTION RATIONALE
    # --------------------------------------------------------

    story.append(Paragraph(
        "Medical Literature Selection Rationale",
        styles["T2DSection"],
    ))

    unique_evidence = _unique_evidence(evidence)

    rationale_map = (
        article_selection_rationale
        if isinstance(article_selection_rationale, dict)
        else {}
    )

    if not unique_evidence:

        story.append(Paragraph(
            "No supporting medical literature was retrieved "
            "for this assessment.",
            styles["T2DBody"],
        ))

    else:

        for index, item in enumerate(
            unique_evidence,
            start=1
        ):

            title = _clean_text(
                item.get("title") or "Title unavailable"
            )

            article_id = _clean_text(
                item.get("article_id") or "Not available"
            )

            rationale = (
                item.get("selection_rationale")
                or item.get("relevance_explanation")
                or item.get("retrieval_reason")
                or item.get("rationale")
                or rationale_map.get(article_id)
            )

            block = [
                Paragraph(
                    f"{index}. {escape(title)}",
                    styles["T2DSubsection"],
                ),
                Paragraph(
                    f"<b>Article ID:</b> {escape(article_id)}",
                    styles["T2DSmall"],
                ),
            ]

            if rationale:

                block.append(Paragraph(
                    "<b>Selection rationale:</b> "
                    + _inline_markup(rationale),
                    styles["T2DBody"],
                ))

            else:

                block.append(Paragraph(
                    "A source-specific selection rationale was "
                    "not supplied to the PDF generator. "
                    "Relevance should be confirmed by reviewing "
                    "the article content against the clinical question.",
                    styles["T2DSmall"],
                ))

            story.append(
                KeepTogether(block)
            )

    # --------------------------------------------------------
    # 06. EVIDENCE REFERENCES
    # --------------------------------------------------------

    story.append(Paragraph(
        "Evidence References",
        styles["T2DSection"],
    ))

    if unique_evidence:

        for index, item in enumerate(
            unique_evidence,
            start=1
        ):

            title = _clean_text(
                item.get("title") or "Title unavailable"
            )

            article_id = _clean_text(
                item.get("article_id") or "Not available"
            )

            source = _clean_text(
                item.get("source") or "Source unavailable"
            )

            year = _clean_text(
                item.get("year")
                or item.get("publication_year")
                or "Not available"
            )

            pmid = _clean_text(
                item.get("pmid") or ""
            )

            doi = _clean_text(
                item.get("doi") or ""
            )

            ref_lines = [
                f"<b>{index}. {escape(title)}</b>",
                f"Article ID: {escape(article_id)}",
                (
                    f"Source: {escape(source)}"
                    f" | Year: {escape(year)}"
                ),
            ]

            if pmid and pmid.lower() != "not available":

                ref_lines.append(
                    f"PMID: {escape(pmid)}"
                )

            if doi and doi.lower() != "not available":

                ref_lines.append(
                    f"DOI: {escape(doi)}"
                )

            story.append(Paragraph(
                "<br/>".join(ref_lines),
                styles["T2DBody"],
            ))

    else:

        story.append(Paragraph(
            "No supporting medical evidence was retrieved.",
            styles["T2DBody"],
        ))

    # --------------------------------------------------------
    # FINAL DISCLAIMER
    # --------------------------------------------------------

    story.append(Spacer(1, 8))

    story.append(HRFlowable(
        width="100%",
        thickness=0.7,
        color=GRID,
    ))

    story.append(Spacer(1, 5))

    story.append(Paragraph(
        "<b>Important Disclaimer</b><br/>"
        "T2D-EviGuide is an MSc Health Informatics and Data Analytics "
        "research prototype. This report is intended to support "
        "research and clinical review. It is not a diagnosis, "
        "does not replace professional medical judgement, and "
        "must not be used independently to make treatment "
        "decisions. All findings require appropriate human review.",
        styles["T2DSmall"],
    ))

    # --------------------------------------------------------
    # BUILD PDF
    # --------------------------------------------------------

    def decorate(canvas, doc):

        _page_decorations(
            canvas,
            doc,
            regular_font
        )

    document.build(
        story,
        onFirstPage=decorate,
        onLaterPages=decorate,
    )

    buffer.seek(0)

    return buffer.getvalue()