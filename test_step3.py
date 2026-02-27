# test_step3.py
from services.pdf_parser import extract_text_from_pdf
from services.normalizer import parse_lab_values
from services.benchmark_checker import flag_abnormal_values

with open("sample_reports/ravi_kumar_jan2024.pdf", "rb") as f:
    text = extract_text_from_pdf(f.read())

values = parse_lab_values(text)
flagged = flag_abnormal_values(values)

print("\n🔴 ABNORMAL:")
for v in flagged:
    if v["status"] != "normal":
        print(f"  {v['test_name']}: {v['value']} ({v['status'].upper()})")

print("\n✅ NORMAL:")
for v in flagged:
    if v["status"] == "normal":
        print(f"  {v['test_name']}: {v['value']}")