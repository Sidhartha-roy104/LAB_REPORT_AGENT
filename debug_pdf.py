#!/usr/bin/env python3
"""Debug PDF extraction and parsing."""

from services.pdf_parser import extract_text_from_pdf
from services.normalizer import parse_lab_values

PDF_PATH = "sample_reports/ravi_kumar_apr2024.pdf"

print(f"Testing PDF: {PDF_PATH}\n")

# Step 1: Extract text
print("=" * 60)
print("STEP 1: Extracting text from PDF")
print("=" * 60)

with open(PDF_PATH, "rb") as f:
    file_bytes = f.read()

raw_text = extract_text_from_pdf(file_bytes)
print(f"Extracted text length: {len(raw_text)} characters\n")
print("First 500 characters of extracted text:")
print(raw_text[:500])
print("\n...\n")
print("Last 500 characters of extracted text:")
print(raw_text[-500:])

# Step 2: Parse lab values
print("\n" + "=" * 60)
print("STEP 2: Parsing lab values")
print("=" * 60)

parsed_values = parse_lab_values(raw_text)
print(f"Parsed {len(parsed_values) if parsed_values else 0} lab values\n")

if parsed_values:
    print("Parsed values:")
    for v in parsed_values[:5]:
        print(f"  {v}")
else:
    print("❌ No lab values parsed!")
    print("\nThis might mean:")
    print("  1. The PDF format is not recognized")
    print("  2. The text extraction returned empty/invalid text")
    print("  3. The parser doesn't recognize the lab value format")
