from pymongo import MongoClient
from datetime import datetime
import uuid

client = MongoClient("mongodb://localhost:27017")
db = client["health_agent"]

patients_col = db["patients"]
reports_col  = db["reports"]


def generate_patient_id(name: str) -> str:
    initials = name[:3].upper()
    unique   = str(uuid.uuid4())[:4].upper()
    return f"PAT-{initials}-{datetime.now().year}-{unique}"


def create_patient(data: dict) -> dict:
    patient = {
        "patient_id":         generate_patient_id(data["name"]),
        "name":               data["name"],
        "age":                data["age"],
        "gender":             data.get("gender", ""),
        "blood_group":        data.get("blood_group", ""),
        "chronic_conditions": data.get("chronic_conditions", []),
        "allergies":          data.get("allergies", []),
        "injuries":           data.get("injuries", []),
        "created_at":         datetime.now().isoformat()
    }
    patients_col.insert_one(patient)
    patient.pop("_id", None)
    return patient


def get_patient(patient_id: str) -> dict:
    p = patients_col.find_one({"patient_id": patient_id}, {"_id": 0})
    return p


def save_report(patient_id: str, data: dict) -> dict:
    report = {
        "patient_id":      patient_id,
        "report_date":     data["report_date"],
        "filename":        data["filename"],
        "all_values":      data["all_values"],
        "abnormal_values": data["abnormal_values"],
        "summary":         data["summary"],
        "suggestions":     data["suggestions"],
        "doctor_recs":     data.get("doctor_recs", {}),
        "uploaded_at":     datetime.now().isoformat()
    }
    reports_col.insert_one(report)
    report.pop("_id", None)
    return report


def get_reports(patient_id: str) -> list:
    return list(reports_col.find(
        {"patient_id": patient_id},
        {"_id": 0}
    ).sort("report_date", 1))


# Alias so routes/reports.py works too
def get_patient_reports(patient_id: str) -> list:
    return get_reports(patient_id)


def get_trends(patient_id: str) -> dict:
    reports = get_reports(patient_id)
    if len(reports) < 2:
        return {}

    trends = {}
    for report in reports:
        for v in report.get("all_values", []):
            name = v["test_name"]
            if name not in trends:
                trends[name] = []
            try:
                trends[name].append({
                    "date":   report["report_date"],
                    "value":  float(v["value"]),
                    "status": v["status"]
                })
            except:
                pass

    return {k: v for k, v in trends.items() if len(v) >= 2}