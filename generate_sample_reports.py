from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER
import os

os.makedirs("sample_reports", exist_ok=True)

PATIENTS = [
    {
        "filename": "sample_reports/ravi_kumar_jan2024.pdf",
        "name": "Ravi Kumar",
        "age": 45, "gender": "Male", "blood_group": "O+",
        "date": "10-Jan-2024", "report_no": "LAB-2024-001",
        "hospital": "Apollo Diagnostics, Hyderabad",
        "tests": [
            ["COMPLETE BLOOD COUNT", "", "", "", ""],
            ["Hemoglobin", "13.2", "g/dL", "13.5 - 17.5", "LOW"],
            ["WBC Count", "7200", "cells/cmm", "4000 - 11000", "NORMAL"],
            ["Platelet Count", "2.1", "lakh/cmm", "1.5 - 4.0", "NORMAL"],
            ["DIABETES PANEL", "", "", "", ""],
            ["Fasting Blood Glucose", "108", "mg/dL", "70 - 100", "HIGH"],
            ["HbA1c", "5.9", "%", "Below 5.7", "HIGH"],
            ["Post Prandial Glucose", "148", "mg/dL", "Below 140", "HIGH"],
            ["LIPID PROFILE", "", "", "", ""],
            ["Total Cholesterol", "198", "mg/dL", "Below 200", "NORMAL"],
            ["LDL Cholesterol", "128", "mg/dL", "Below 130", "NORMAL"],
            ["HDL Cholesterol", "42", "mg/dL", "Above 40", "NORMAL"],
            ["Triglycerides", "160", "mg/dL", "Below 150", "HIGH"],
            ["KIDNEY FUNCTION", "", "", "", ""],
            ["Serum Creatinine", "1.1", "mg/dL", "0.6 - 1.2", "NORMAL"],
            ["THYROID", "", "", "", ""],
            ["TSH", "3.2", "mIU/L", "0.4 - 4.0", "NORMAL"],
        ]
    },
    {
        "filename": "sample_reports/ravi_kumar_apr2024.pdf",
        "name": "Ravi Kumar",
        "age": 45, "gender": "Male", "blood_group": "O+",
        "date": "15-Apr-2024", "report_no": "LAB-2024-089",
        "hospital": "Apollo Diagnostics, Hyderabad",
        "tests": [
            ["COMPLETE BLOOD COUNT", "", "", "", ""],
            ["Hemoglobin", "12.9", "g/dL", "13.5 - 17.5", "LOW"],
            ["WBC Count", "8100", "cells/cmm", "4000 - 11000", "NORMAL"],
            ["Platelet Count", "1.9", "lakh/cmm", "1.5 - 4.0", "NORMAL"],
            ["DIABETES PANEL", "", "", "", ""],
            ["Fasting Blood Glucose", "118", "mg/dL", "70 - 100", "HIGH"],
            ["HbA1c", "6.4", "%", "Below 5.7", "HIGH"],
            ["Post Prandial Glucose", "172", "mg/dL", "Below 140", "HIGH"],
            ["LIPID PROFILE", "", "", "", ""],
            ["Total Cholesterol", "212", "mg/dL", "Below 200", "HIGH"],
            ["LDL Cholesterol", "142", "mg/dL", "Below 130", "HIGH"],
            ["HDL Cholesterol", "39", "mg/dL", "Above 40", "LOW"],
            ["Triglycerides", "188", "mg/dL", "Below 150", "HIGH"],
            ["KIDNEY FUNCTION", "", "", "", ""],
            ["Serum Creatinine", "1.2", "mg/dL", "0.6 - 1.2", "NORMAL"],
            ["THYROID", "", "", "", ""],
            ["TSH", "3.8", "mIU/L", "0.4 - 4.0", "NORMAL"],
        ]
    },
    {
        "filename": "sample_reports/ravi_kumar_aug2024.pdf",
        "name": "Ravi Kumar",
        "age": 45, "gender": "Male", "blood_group": "O+",
        "date": "20-Aug-2024", "report_no": "LAB-2024-201",
        "hospital": "Apollo Diagnostics, Hyderabad",
        "tests": [
            ["COMPLETE BLOOD COUNT", "", "", "", ""],
            ["Hemoglobin", "12.4", "g/dL", "13.5 - 17.5", "LOW"],
            ["WBC Count", "8800", "cells/cmm", "4000 - 11000", "NORMAL"],
            ["Platelet Count", "1.8", "lakh/cmm", "1.5 - 4.0", "NORMAL"],
            ["DIABETES PANEL", "", "", "", ""],
            ["Fasting Blood Glucose", "132", "mg/dL", "70 - 100", "HIGH"],
            ["HbA1c", "6.8", "%", "Below 5.7", "HIGH"],
            ["Post Prandial Glucose", "198", "mg/dL", "Below 140", "HIGH"],
            ["LIPID PROFILE", "", "", "", ""],
            ["Total Cholesterol", "228", "mg/dL", "Below 200", "HIGH"],
            ["LDL Cholesterol", "158", "mg/dL", "Below 130", "HIGH"],
            ["HDL Cholesterol", "36", "mg/dL", "Above 40", "LOW"],
            ["Triglycerides", "215", "mg/dL", "Below 150", "HIGH"],
            ["KIDNEY FUNCTION", "", "", "", ""],
            ["Serum Creatinine", "1.3", "mg/dL", "0.6 - 1.2", "HIGH"],
            ["THYROID", "", "", "", ""],
            ["TSH", "4.8", "mIU/L", "0.4 - 4.0", "HIGH"],
        ]
    }
]


def generate_report(patient):
    doc = SimpleDocTemplate(
        patient["filename"], pagesize=A4,
        rightMargin=15*mm, leftMargin=15*mm,
        topMargin=15*mm, bottomMargin=15*mm
    )
    story = []
    header_style = ParagraphStyle("h", fontSize=16, fontName="Helvetica-Bold",
                                  textColor=colors.HexColor("#1a56db"),
                                  alignment=TA_CENTER, spaceAfter=4)
    sub_style = ParagraphStyle("s", fontSize=9, fontName="Helvetica",
                               textColor=colors.gray, alignment=TA_CENTER,
                               spaceAfter=10)
    story.append(Paragraph(patient["hospital"], header_style))
    story.append(Paragraph("Diagnostic Laboratory | NABL Accredited", sub_style))

    info_data = [
        ["Patient Name:", patient["name"], "Report No:", patient["report_no"]],
        ["Age / Gender:", f"{patient['age']} Yrs / {patient['gender']}",
         "Date:", patient["date"]],
        ["Blood Group:", patient["blood_group"], "Ref. Doctor:", "Dr. Self"],
    ]
    info_table = Table(info_data, colWidths=[38*mm, 60*mm, 32*mm, 50*mm])
    info_table.setStyle(TableStyle([
        ("FONTNAME", (0,0), (-1,-1), "Helvetica"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold"),
        ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#f0f4ff")),
        ("PADDING", (0,0), (-1,-1), 5),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#c0cce8")),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 10))

    header_row = ["Test Name", "Result", "Unit", "Reference Range", "Status"]
    table_data = [header_row] + patient["tests"]
    results_table = Table(table_data,
                          colWidths=[68*mm, 22*mm, 20*mm, 42*mm, 22*mm],
                          repeatRows=1)

    style_cmds = [
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a56db")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 8.5),
        ("PADDING", (0,0), (-1,-1), 5),
        ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#d0d8f0")),
        ("ROWBACKGROUNDS", (0,1), (-1,-1),
         [colors.white, colors.HexColor("#f8f9ff")]),
    ]
    for i, test in enumerate(patient["tests"], start=1):
        if test[1] == "":
            style_cmds += [
                ("BACKGROUND", (0,i), (-1,i), colors.HexColor("#dbeafe")),
                ("FONTNAME", (0,i), (0,i), "Helvetica-Bold"),
                ("SPAN", (0,i), (-1,i)),
            ]
        elif test[4] == "HIGH":
            style_cmds += [
                ("TEXTCOLOR", (1,i), (1,i), colors.HexColor("#dc2626")),
                ("BACKGROUND", (4,i), (4,i), colors.HexColor("#fee2e2")),
                ("TEXTCOLOR", (4,i), (4,i), colors.HexColor("#dc2626")),
            ]
        elif test[4] == "LOW":
            style_cmds += [
                ("TEXTCOLOR", (1,i), (1,i), colors.HexColor("#d97706")),
                ("BACKGROUND", (4,i), (4,i), colors.HexColor("#fff3cd")),
            ]

    results_table.setStyle(TableStyle(style_cmds))
    story.append(results_table)
    doc.build(story)
    print(f"✅ Generated: {patient['filename']}")


if __name__ == "__main__":
    print("Generating 3 sample lab reports for Ravi Kumar...\n")
    for p in PATIENTS:
        generate_report(p)
    print("\nDone! Files in sample_reports/ folder")
    print("Next run: python test_step1.py")