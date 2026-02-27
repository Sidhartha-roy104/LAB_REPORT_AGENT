from fpdf import FPDF
from datetime import datetime


def clean_text(text: str) -> str:
    """Remove special characters unsupported by FPDF Helvetica font"""
    return (str(text)
            .replace("—", "-")
            .replace("–", "-")
            .replace(u"\u2014", "-")
            .replace(u"\u2013", "-")
            .replace("\u201c", '"')
            .replace("\u201d", '"')
            .replace("\u2018", "'")
            .replace("\u2019", "'")
            .replace("\u2026", "...")
            .replace("\u2022", "-")
            .encode("latin-1", "replace")
            .decode("latin-1"))


def export_health_report(
    patient: dict,
    flagged_values: list,
    summary: str,
    suggestions: dict,
    doctor_recs: dict
    # health_score: int
) -> bytes:

    pdf = FPDF()
    pdf.add_page()

    # Header
    pdf.set_fill_color(26, 86, 219)
    pdf.rect(0, 0, 210, 35, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_xy(10, 8)
    pdf.cell(0, 10, "Health Intelligence Report", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_x(10)
    pdf.cell(0, 6,
             f"Generated on {datetime.now().strftime('%d %b %Y %I:%M %p')}",
             ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(15)

    # Disclaimer
    pdf.set_fill_color(254, 243, 199)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_x(10)
    pdf.multi_cell(
        190, 5,
        "DISCLAIMER: This report is for awareness only and does not "
        "constitute medical advice. Always consult a qualified doctor.",
        fill=True
    )
    pdf.ln(4)

    # Patient Info
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(26, 86, 219)
    pdf.cell(0, 8, "Patient Information", ln=True)
    pdf.set_draw_color(26, 86, 219)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(3)

    pdf.set_text_color(0, 0, 0)
    info = [
        ("Name",        patient.get("name", "N/A")),
        ("Age",         str(patient.get("age", "N/A"))),
        ("Blood Group", patient.get("blood_group", "N/A")),
        ("Patient ID",  patient.get("patient_id", "N/A")),
        ("Conditions",  ", ".join(
            patient.get("chronic_conditions", [])) or "None"),
    ]
    for label, value in info:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_x(10)
        pdf.cell(50, 7, label + ":", ln=False)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 7, clean_text(value), ln=True)
    pdf.ln(4)

    # Health Score
    # pdf.set_font("Helvetica", "B", 13)
    # pdf.set_text_color(26, 86, 219)
    # pdf.cell(0, 8, "Overall Health Score", ln=True)
    # pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    # pdf.ln(3)

    # if health_score >= 80:
    #     r, g, b = 22, 163, 74
    #     label = "GOOD"
    # elif health_score >= 60:
    #     r, g, b = 217, 119, 6
    #     label = "NEEDS ATTENTION"
    # else:
    #     r, g, b = 220, 38, 38
    #     label = "CRITICAL"

    # pdf.set_text_color(r, g, b)
    # pdf.set_font("Helvetica", "B", 28)
    # pdf.set_x(10)
    # pdf.cell(0, 14, f"{health_score}/100 - {label}", ln=True)
    # pdf.set_text_color(0, 0, 0)
    # pdf.ln(4)

    # AI Summary
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(26, 86, 219)
    pdf.cell(0, 8, "AI Health Summary", ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(3)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_fill_color(239, 246, 255)
    pdf.set_x(10)
    pdf.multi_cell(190, 6, clean_text(summary), fill=True)
    pdf.ln(4)

    # Abnormal Values
    abnormal = [v for v in flagged_values if v["status"] != "normal"]
    normal   = [v for v in flagged_values if v["status"] == "normal"]

    if abnormal:
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(220, 38, 38)
        pdf.cell(0, 8, f"Abnormal Values ({len(abnormal)})", ln=True)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(3)

        # Table header
        pdf.set_fill_color(220, 38, 38)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_x(10)
        pdf.cell(60, 7, "Test Name",     fill=True, border=1)
        pdf.cell(25, 7, "Value",         fill=True, border=1)
        pdf.cell(25, 7, "Unit",          fill=True, border=1)
        pdf.cell(20, 7, "Status",        fill=True, border=1)
        pdf.cell(60, 7, "What it means", fill=True, border=1)
        pdf.ln()

        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Helvetica", "", 8)
        for i, v in enumerate(abnormal):
            bg = (254, 226, 226) if i % 2 == 0 else (255, 240, 240)
            pdf.set_fill_color(*bg)
            pdf.set_x(10)
            explanation = clean_text(v.get("explanation", ""))[:70]
            pdf.cell(60, 6, clean_text(v["test_name"]), fill=True, border=1)
            pdf.cell(25, 6, str(v["value"]),             fill=True, border=1)
            pdf.cell(25, 6, clean_text(v["unit"]),       fill=True, border=1)
            pdf.cell(20, 6, v["status"].upper(),         fill=True, border=1)
            pdf.cell(60, 6, explanation,                 fill=True, border=1)
            pdf.ln()
        pdf.ln(4)

    # Normal Values
    if normal:
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(22, 163, 74)
        pdf.cell(0, 8, f"Normal Values ({len(normal)})", ln=True)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(3)
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(0, 0, 0)
        normal_text = clean_text("  |  ".join([
            f"{v['test_name']}: {v['value']} {v['unit']}"
            for v in normal
        ]))
        pdf.set_fill_color(240, 253, 244)
        pdf.set_x(10)
        pdf.multi_cell(190, 6, normal_text, fill=True)
        pdf.ln(4)

    # Doctor Recommendations
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(26, 86, 219)
    pdf.cell(0, 8, "Recommended Doctors", ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(3)

    primary = doctor_recs.get("primary", {})
    if primary:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(0, 0, 0)
        pdf.set_x(10)
        pdf.cell(
            0, 7,
            f"Primary: {clean_text(primary.get('specialist',''))} "
            f"- {clean_text(primary.get('urgency_label',''))}",
            ln=True
        )
        pdf.set_font("Helvetica", "", 9)
        pdf.set_x(10)
        pdf.multi_cell(190, 5, clean_text(primary.get("reason", "")))

    for spec in doctor_recs.get("specialists", []):
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_x(10)
        pdf.cell(
            0, 6,
            f"- {clean_text(spec.get('specialist',''))} "
            f"({clean_text(spec.get('urgency_label',''))})",
            ln=True
        )
        pdf.set_font("Helvetica", "", 9)
        pdf.set_x(14)
        pdf.multi_cell(186, 5, clean_text(spec.get("reason", "")))
    pdf.ln(4)

    # Health Suggestions
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(26, 86, 219)
    pdf.cell(0, 8, "Health Suggestions", ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(3)
    pdf.set_text_color(0, 0, 0)

    for s in suggestions.get("suggestions", []):
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_x(10)
        pdf.cell(
            0, 6,
            f"{s.get('category','').upper()} "
            f"[{s.get('priority','').upper()} PRIORITY]",
            ln=True
        )
        pdf.set_font("Helvetica", "", 9)
        pdf.set_x(14)
        pdf.multi_cell(186, 5, clean_text(s.get("message", "")))

    questions = suggestions.get("doctor_questions", [])
    if questions:
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_x(10)
        pdf.cell(0, 7, "Questions to Ask Your Doctor:", ln=True)
        pdf.set_font("Helvetica", "", 9)
        for i, q in enumerate(questions, 1):
            pdf.set_x(14)
            pdf.multi_cell(186, 5, clean_text(f"{i}. {q}"))

    # Footer
    pdf.set_y(-20)
    pdf.set_fill_color(26, 86, 219)
    pdf.rect(0, pdf.get_y(), 210, 20, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_x(10)
    pdf.cell(
        0, 10,
        "Health Intelligence Agent | For awareness only | "
        "Not a substitute for professional medical advice",
        align="C"
    )

    return bytes(pdf.output())