from services.normalizer import call_ollama
import json
import re


def generate_plain_summary(flagged_values: list, patient_context: dict = None) -> str:

    abnormal = [v for v in flagged_values if v["status"] != "normal"]
    normal = [v for v in flagged_values if v["status"] == "normal"]

    abnormal_text = "\n".join([
        f"- {v['test_name']}: {v['value']} {v['unit']} ({v['status'].upper()})"
        for v in abnormal
    ]) if abnormal else "None"

    normal_text = ", ".join([
        f"{v['test_name']} ({v['value']} {v['unit']})"
        for v in normal
    ]) if normal else "None"

    # Build context simply — no complex formatting
    age = patient_context.get("age", "") if patient_context else ""
    conditions = ", ".join(patient_context.get("conditions", [])) if patient_context else ""

    prompt = f"""
You are a friendly health assistant. A patient wants to understand their lab report.

Patient age: {age}
Known conditions: {conditions if conditions else "None"}

ABNORMAL TEST VALUES:
{abnormal_text}

NORMAL TEST VALUES:
{normal_text}

Write a simple health summary. Follow these rules exactly:
- Write in simple English that anyone can understand
- Explain what each abnormal value means for daily life
- Do not use complex medical terms
- Be warm and reassuring, not scary
- Point out any patterns you see
- End with 3 specific questions to ask the doctor
- Keep it under 300 words
- Do NOT mention allergies or medications

Start writing the summary now:
"""
    return call_ollama(prompt, max_tokens=600)


def generate_health_suggestions(flagged_values: list, patient_context: dict = None) -> dict:

    abnormal = [v for v in flagged_values if v["status"] != "normal"]

    if not abnormal:
        return {
            "alerts": [],
            "suggestions": [{
                "category": "lifestyle",
                "priority": "low",
                "message": "All values are in normal range. Keep up your healthy habits!"
            }],
            "doctor_questions": [
                "When should I do my next routine checkup?",
                "Are my current results good for my age?",
                "Any lifestyle changes I should consider?"
            ]
        }

    abnormal_text = "\n".join([
        f"- {v['test_name']}: {v['value']} {v['unit']} "
        f"({v['status'].upper()}) — {v['explanation']}"
        for v in abnormal
    ])

    prompt = f"""
A patient has these abnormal lab values:
{abnormal_text}

Generate health suggestions. Return ONLY valid JSON, no explanation, no backticks.

Return exactly this structure:
{{
  "alerts": [
    {{
      "title": "Short alert title",
      "message": "One sentence why this needs attention"
    }}
  ],
  "suggestions": [
    {{
      "category": "diet",
      "priority": "high",
      "message": "Specific food advice based on the abnormal values"
    }},
    {{
      "category": "exercise",
      "priority": "medium", 
      "message": "Specific exercise recommendation"
    }},
    {{
      "category": "followup",
      "priority": "high",
      "message": "Which doctor to see and how soon"
    }}
  ],
  "doctor_questions": [
    "First specific question based on abnormal values",
    "Second specific question based on abnormal values",
    "Third specific question based on abnormal values"
  ]
}}

Important: doctor_questions must be SPECIFIC to these abnormal values, not generic placeholders.
JSON only:
"""

    response = call_ollama(prompt, max_tokens=700)

    try:
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
    except:
        pass

    return {
        "alerts": [{"title": "Abnormal Values Found",
                    "message": "Please consult your doctor."}],
        "suggestions": [{"category": "followup", "priority": "high",
                         "message": "Schedule appointment with your doctor."}],
        "doctor_questions": [
            "What do my abnormal results mean?",
            "What lifestyle changes should I make?",
            "When should I retest?"
        ]
    }
def recommend_doctors(flagged_values: list, patient_context: dict = None) -> dict:

    abnormal = [v for v in flagged_values if v["status"] != "normal"]

    if not abnormal:
        return {
            "primary": {
                "specialist": "General Physician",
                "reason": "For routine health checkup",
                "urgency": "low",
                "urgency_label": "Within 3 months"
            },
            "specialists": []
        }

    abnormal_text = "\n".join([
        f"- {v['test_name']}: {v['value']} {v['unit']} ({v['status'].upper()})"
        for v in abnormal
    ])

    conditions = ", ".join(patient_context.get("conditions", [])) \
                 if patient_context else ""

    prompt = f"""
A patient has these abnormal lab values:
{abnormal_text}

Known conditions: {conditions if conditions else "None"}

Based on these abnormal values, recommend the right doctors.
Return ONLY valid JSON. No explanation, no backticks, no markdown.

Return exactly this structure:
{{
  "primary": {{
    "specialist": "Doctor type to visit first",
    "reason": "Why this doctor specifically",
    "urgency": "high",
    "urgency_label": "Within 1 week"
  }},
  "specialists": [
    {{
      "specialist": "Specialist name",
      "reason": "Which abnormal value needs this specialist",
      "urgency": "medium",
      "urgency_label": "Within 2-4 weeks"
    }}
  ]
}}

Doctor mapping rules:
- High HbA1c or blood glucose → Diabetologist or Endocrinologist
- Low hemoglobin → Hematologist
- High cholesterol or triglycerides → Cardiologist
- High creatinine → Nephrologist
- High SGPT or SGOT → Hepatologist
- High or low TSH → Endocrinologist
- High WBC → General Physician
- urgency high = within 1 week
- urgency medium = within 2 to 4 weeks
- urgency low = within 1 to 3 months

JSON only:
"""

    response = call_ollama(prompt, max_tokens=500)

    try:
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
    except:
        pass

    # Fallback if Ollama fails
    return {
        "primary": {
            "specialist": "General Physician",
            "reason": "To review your abnormal lab values",
            "urgency": "medium",
            "urgency_label": "Within 2 weeks"
        },
        "specialists": []
    }