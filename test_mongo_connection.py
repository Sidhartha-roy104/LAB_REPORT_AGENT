#!/usr/bin/env python3
"""Test MongoDB connection and sample data retrieval."""

from database.mongo import get_patient, get_patient_reports, get_trends

print("=== Testing Python MongoDB Connection ===\n")

# Test 1: Get patient
print("Test 1: Retrieving patient data")
patient = get_patient("PAT-JOH-2026-A1B2")
if patient:
    print(f"✓ Found patient: {patient['name']} (ID: {patient['patient_id']})")
    print(f"  Age: {patient['age']}, Blood Group: {patient['blood_group']}")
else:
    print("✗ Patient not found")

# Test 2: Get patient reports
print("\nTest 2: Retrieving patient reports")
reports = get_patient_reports("PAT-JOH-2026-A1B2")
print(f"✓ Found {len(reports)} reports for patient")
for i, report in enumerate(reports, 1):
    print(f"  Report {i}: {report['report_date']} - {len(report['abnormal_values'])} abnormal values")

# Test 3: Get trends
print("\nTest 3: Retrieving patient trends")
trends = get_trends("PAT-JOH-2026-A1B2")
if trends:
    print(f"✓ Trends available for {len(trends)} tests:")
    for test_name, values in trends.items():
        print(f"  - {test_name}: {len(values)} data points")
else:
    print("✗ Not enough data for trends")

print("\n=== Connection Test Complete ===")
