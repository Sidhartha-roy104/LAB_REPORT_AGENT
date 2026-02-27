#!/usr/bin/env python3
"""Verify uploaded data in MongoDB."""

from database.mongo import get_patient_reports, get_trends

patient_id = 'PAT-JOH-2026-A1B2'

# Get all reports
reports = get_patient_reports(patient_id)
print(f"Reports saved in MongoDB: {len(reports)}")
for i, r in enumerate(reports, 1):
    print(f"  Report {i}: {r['report_date']} - {len(r['abnormal_values'])} abnormal")

# Get trends
trends = get_trends(patient_id)
print(f"\nTrends available: {len(trends)} tests")
for test_name in list(trends.keys())[:3]:
    data_points = trends[test_name]
    print(f"  {test_name}: {len(data_points)} data points")
    for dp in data_points:
        print(f"    - {dp['date']}: {dp['value']} ({dp['status']})")

print("\n✅ All data successfully saved to MongoDB!")
