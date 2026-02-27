# from fastapi import APIRouter
# from database.db import reports_collection

# router = APIRouter()

# @router.post("/test-save")
# def test_save():
#     reports_collection.insert_one({"status": "saved from api"})
#     return {"message": "Saved successfully"}
from fastapi import APIRouter, UploadFile, File
from database.mongo import save_report, get_trends, get_patient
import datetime

router = APIRouter()

@router.post("/upload/{patient_id}")
async def upload_and_analyze(patient_id: str, file: UploadFile = File(...)):

    # 1️⃣ Read file contents
    contents = await file.read()

    # 2️⃣ (Later) Send contents to PDF parser service
    # For now, dummy analysis
    analysis_result = {
        "hemoglobin": {
            "value": 9.5,
            "status": "Low"
        },
        "vitamin_d": {
            "value": 12,
            "status": "Deficient"
        }
    }

    # 3️⃣ Save to MongoDB
    report_data = {
        "patient_id": patient_id,
        "filename": file.filename,
        "analysis": analysis_result,
        "created_at": datetime.datetime.utcnow()
    }

    reports_collection.insert_one(report_data)

    # 4️⃣ Return JSON response
    return {
        "message": "Report uploaded and analyzed successfully",
        "data": report_data
    }