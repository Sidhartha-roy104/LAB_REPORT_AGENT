#!/usr/bin/env python3
"""Test PDF upload to the FastAPI backend."""

import requests
import sys

API_URL = "http://localhost:8000/api/reports/upload"
PATIENT_ID = "PAT-JOH-2026-A1B2"  # Use existing patient
PDF_PATH = "sample_reports/ravi_kumar_apr2024.pdf"
REPORT_DATE = "2026-02-27"

def test_pdf_upload():
    """Upload PDF to the API and print response."""
    
    print(f"Testing API at: {API_URL}")
    print(f"Patient ID: {PATIENT_ID}")
    print(f"PDF File: {PDF_PATH}")
    print(f"Report Date: {REPORT_DATE}\n")
    
    try:
        # Open and upload the PDF file
        with open(PDF_PATH, "rb") as f:
            files = {"file": (PDF_PATH, f, "application/pdf")}
            params = {
                "patient_id": PATIENT_ID,
                "report_date": REPORT_DATE
            }
            
            print("Uploading PDF...")
            response = requests.post(
                f"{API_URL}/{PATIENT_ID}",
                files=files,
                params={"report_date": REPORT_DATE}
            )
        
        print(f"Status Code: {response.status_code}")
        print("Response:")
        import json
        result = response.json()
        print(json.dumps(result, indent=2))
        
        if response.status_code == 200:
            print("\n✅ Upload successful!")
            
            # Get the analysis results
            if result.get("success"):
                data = result.get("data", {})
                print(f"\nAnalysis Summary:")
                print(f"  Total Tests: {data.get('total_tests')}")
                print(f"  Abnormal Count: {data.get('abnormal_count')}")
                print(f"  Summary: {data.get('summary')}")
                
                # Try fetching trends
                print("\nFetching trends...")
                trends_response = requests.get(f"http://localhost:8000/api/reports/trends/{PATIENT_ID}")
                if trends_response.status_code == 200:
                    trends = trends_response.json()
                    print(f"Trends Response: {json.dumps(trends, indent=2)}")
        else:
            print(f"\n❌ Upload failed!")
            
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Could not connect to API. Is the server running?")
        print("Start the server with: uvicorn main:app --reload")
        sys.exit(1)
    except FileNotFoundError:
        print(f"❌ ERROR: PDF file not found: {PDF_PATH}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ ERROR: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_pdf_upload()
