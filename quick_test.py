print("Starting full pipeline test...\n")

from services.pdf_parser import extract_text_from_pdf
from services.normalizer import parse_lab_values
from services.benchmark_checker import flag_abnormal_values
from services.summarizer import generate_plain_summary, generate_health_suggestions
import json

# Step 1 - Extract
print("Step 1: Extracting PDF text...")
with open("sample_reports/ravi_kumar_jan2024.pdf", "rb") as f:
    text = extract_text_from_pdf(f.read())
print(f"✅ Extracted {len(text)} characters\n")

# Step 2 - Parse
print("Step 2: Parsing lab values (wait 30-60 sec)...")
values = parse_lab_values(text)
print(f"✅ Parsed {len(values)} values\n")

# Step 3 - Flag
print("Step 3: Checking benchmarks...")
flagged = flag_abnormal_values(values)
abnormal = [v for v in flagged if v["status"] != "normal"]
normal = [v for v in flagged if v["status"] == "normal"]
print(f"✅ Found {len(abnormal)} abnormal, {len(normal)} normal\n")

print("🔴 ABNORMAL VALUES:")
for v in abnormal:
    print(f"  {v['test_name']}: {v['value']} {v['unit']} → {v['status'].upper()}")

print("\n✅ NORMAL VALUES:")
for v in normal:
    print(f"  {v['test_name']}: {v['value']} {v['unit']}")

# Step 4 - Summary
print("\nStep 4: Generating AI summary (wait 60-90 sec)...")
context = {"age": 45, "conditions": ["Hypertension"], "allergies": "Penicillin"}
summary = generate_plain_summary(flagged, context)
print("\n🧠 AI SUMMARY:")
print(summary)

# Step 5 - Suggestions
print("\nStep 5: Generating health suggestions...")
suggestions = generate_health_suggestions(flagged, context)
print("\n💡 SUGGESTIONS:")
print(json.dumps(suggestions, indent=2))

print("\n✅ ALL STEPS COMPLETE — Pipeline working!")