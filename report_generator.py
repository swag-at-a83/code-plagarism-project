from io import BytesIO
from datetime import datetime

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch


def generate_pdf_report(username, similarity, risk_level):
    """
    Generates a professional plagiarism report PDF.
    Returns: BytesIO buffer (ready for Streamlit download)
    """

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer)
    elements = []

    styles = getSampleStyleSheet()

    # ---------------- TITLE ----------------
    elements.append(
        Paragraph("<b>Code Plagiarism Detection Report</b>", styles["Title"])
    )
    elements.append(Spacer(1, 0.4 * inch))

    # ---------------- TIMESTAMP ----------------
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ---------------- DATA TABLE ----------------
    data = [
        ["Username", username],
        ["Similarity Score", f"{similarity:.2f}%"],
        ["Risk Level", risk_level],
        ["Generated On", current_time],
    ]

    table = Table(data, colWidths=[150, 300])

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 11),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    elements.append(table)

    elements.append(Spacer(1, 0.5 * inch))

    # ---------------- FOOTER ----------------
    elements.append(
        Paragraph(
            "This report was generated automatically by the Code Plagiarism Detection System.",
            styles["Normal"]
        )
    )

    # ---------------- BUILD PDF ----------------
    doc.build(elements)

    buffer.seek(0)
    return buffer
