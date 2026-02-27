from fastapi import APIRouter, UploadFile, File, HTTPException
from services.pdf_parser import extract_text_from_pdf
from services.normalizer import parse_lab_values
from services.benchmark_checker import flag_abnormal_values
from services.summarizer import generate_plain_summary, generate_health_suggestions
from database.mongo import save_report, get_patient, get_trends
import datetime

router = APIRouter()


# ================================
# 📄 Upload & Analyze Report
# ================================
@router.post("/upload/{patient_id}")
async def upload_and_analyze(
    patient_id: str,
    file: UploadFile = File(...),
    report_date: str = ""
):
    # 1️⃣ Validate file type
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    # 2️⃣ Validate patient exists
    patient = get_patient(patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    # 3️⃣ Read file
    file_bytes = await file.read()

    # 4️⃣ Extract raw text
    raw_text = extract_text_from_pdf(file_bytes)
    if not raw_text.strip():
        raise HTTPException(status_code=422, detail="Could not extract text from PDF")

    # 5️⃣ Parse lab values
    parsed_values = parse_lab_values(raw_text)
    if not parsed_values:
        raise HTTPException(status_code=422, detail="Could not parse lab values")

    # 6️⃣ Flag abnormal values
    flagged_values = flag_abnormal_values(parsed_values)

    # 7️⃣ Prepare patient context
    patient_context = {
        "age": patient.get("age"),
        "conditions": patient.get("chronic_conditions", []),
        "allergies": [a["name"] for a in patient.get("allergies", [])]
    }

    # 8️⃣ Generate AI outputs
    summary = generate_plain_summary(flagged_values, patient_context)
    suggestions = generate_health_suggestions(flagged_values, patient_context)

    # 9️⃣ Filter abnormal values
    abnormal = [v for v in flagged_values if v.get("status") != "normal"]

    # 🔟 Auto-set report date if not provided
    if not report_date:
        report_date = datetime.date.today().isoformat()

    # 1️⃣1️⃣ Prepare report document
    report_data = {
        "patient_id": patient_id,
        "report_date": report_date,
        "filename": file.filename,
        "all_values": flagged_values,
        "abnormal_values": abnormal,
        "summary": summary,
        "suggestions": suggestions,
        "uploaded_at": datetime.datetime.utcnow()
    }

    # 1️⃣2️⃣ Save to MongoDB
    save_report(patient_id, report_data)

    # 1️⃣3️⃣ Return frontend-friendly response
    return {
        "success": True,
        "message": f"Report analyzed successfully. {len(abnormal)} abnormal values found.",
        "data": {
            "patient_id": patient_id,
            "report_date": report_date,
            "total_tests": len(flagged_values),
            "abnormal_count": len(abnormal),
            "all_values": flagged_values,
            "abnormal_values": abnormal,
            "summary": summary,
            "suggestions": suggestions
        }
    }


# ================================
# 📈 Get Patient Trends
# ================================
@router.get("/trends/{patient_id}")
async def get_patient_trends(patient_id: str):

    # Validate patient exists
    patient = get_patient(patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    trends = get_trends(patient_id)

    if not trends:
        return {
            "success": False,
            "message": "No reports found. Upload reports to view trends.",
            "data": []
        }

    return {
        "success": True,
        "message": f"{len(trends)} reports found.",
        "data": trends
    }