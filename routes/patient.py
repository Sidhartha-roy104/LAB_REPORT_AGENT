from fastapi import APIRouter, HTTPException
from database.mongo import create_patient, get_patient
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter()

class AllergyModel(BaseModel):
    type: str
    name: str
    reaction: str
    severity: str

class InjuryModel(BaseModel):
    date: str
    type: str
    body_part: str
    severity: str
    notes: Optional[str] = ""

class PatientModel(BaseModel):
    name: str
    age: int
    gender: str
    blood_group: str
    emergency_contact: Optional[str] = ""
    allergies: Optional[List[AllergyModel]] = []
    injuries: Optional[List[InjuryModel]] = []
    chronic_conditions: Optional[List[str]] = []
    medications: Optional[List[dict]] = []

@router.post("/create")
async def create_patient_profile(data: PatientModel):
    patient = create_patient(data.dict())
    return {
        "success": True,
        "data": patient,
        "message": f"Profile created. Patient ID: {patient['patient_id']}"
    }

@router.get("/{patient_id}")
async def get_patient_profile(patient_id: str):
    patient = get_patient(patient_id)
    if not patient:
        raise HTTPException(404, "Patient not found")
    return {"success": True, "data": patient}