# test_step1.py
from services.pdf_parser import extract_text_from_pdf

with open("sample_reports/ravi_kumar_jan2024.pdf", "rb") as f:
    text = extract_text_from_pdf(f.read())

print(text[:1000])  # should show lab report text
print(f"\nTotal characters extracted: {len(text)}")