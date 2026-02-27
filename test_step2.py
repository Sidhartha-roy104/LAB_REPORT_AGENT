# test_step2.py
from services.pdf_parser import extract_text_from_pdf
from services.normalizer import parse_lab_values

with open("sample_reports/ravi_kumar_jan2024.pdf", "rb") as f:
    text = extract_text_from_pdf(f.read())

values = parse_lab_values(text)
print(f"Parsed {len(values)} lab values:")
for v in values:
    print(f"  {v['test_name']}: {v['value']} {v['unit']}")


# **Expected output:**
# ```
# Parsed 18 lab values:
#   Hemoglobin: 13.2 g/dL
#   HbA1c: 5.9 %
#   Fasting Blood Glucose: 108.0 mg/dL
  