# test_step4.py
from services.pdf_parser import extract_text_from_pdf
from services.normalizer import parse_lab_values
from services.benchmark_checker import flag_abnormal_values
from services.summarizer import generate_plain_summary, generate_health_suggestions

with open("sample_reports/ravi_kumar_jan2024.pdf", "rb") as f:
    text = extract_text_from_pdf(f.read())

values = parse_lab_values(text)
flagged = flag_abnormal_values(values)

context = {"age": 45, "conditions": ["Hypertension"], "allergies": "Penicillin"}

print("GENERATING SUMMARY...")
summary = generate_plain_summary(flagged, context)
print(summary)

print("\n\nGENERATING SUGGESTIONS...")
suggestions = generate_health_suggestions(flagged, context)
import json
print(json.dumps(suggestions, indent=2))