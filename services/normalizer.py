# import requests
# import json
# import re

# OLLAMA_URL = "http://localhost:11434/api/generate"
# MODEL = "llama3:latest"

# def call_ollama(prompt: str, max_tokens: int = 1000) -> str:
#     """Send prompt to local Ollama, return response text."""
#     try:
#         response = requests.post(
#             OLLAMA_URL,
#             json={
#                 "model": MODEL,
#                 "prompt": prompt,
#                 "stream": False,
#                 "options": {
#                     "temperature": 0.1,   # low temp = more consistent output
#                     "num_predict": max_tokens
#                 }
#             },
#             timeout=120
#         )
#         return response.json().get("response", "").strip()
#     except requests.exceptions.ConnectionError:
#         raise Exception("Ollama not running. Run: ollama serve")


# def parse_lab_values(raw_text: str) -> list[dict]:
#     """
#     Send raw lab report text to Llama.
#     Get back structured list of test results.
#     """

#     prompt = f"""
# You are a medical data parser. Extract all lab test results from the text below.

# RULES:
# - Return ONLY a valid JSON array. Nothing else.
# - No markdown, no backticks, no explanation.
# - Only include rows with actual numeric values.
# - Skip section headers like "COMPLETE BLOOD COUNT", "LIPID PROFILE" etc.
# - Normalize test names (e.g. "Hb" → "Hemoglobin", "FBS" → "Fasting Blood Glucose")
# - All values must be numbers (float or int), not strings

# OUTPUT FORMAT (return exactly this structure):
# [
#   {{"test_name": "Hemoglobin", "value": 13.2, "unit": "g/dL"}},
#   {{"test_name": "HbA1c", "value": 5.9, "unit": "%"}},
#   {{"test_name": "Fasting Blood Glucose", "value": 108, "unit": "mg/dL"}}
# ]

# LAB REPORT TEXT:
# {raw_text[:3000]}

# JSON array:
# """

#     response = call_ollama(prompt, max_tokens=800)

#     # Extract JSON array from response (even if Llama adds extra text)
#     try:
#         match = re.search(r'\[.*?\]', response, re.DOTALL)
#         if match:
#             parsed = json.loads(match.group())
#             # Validate structure
#             validated = []
#             for item in parsed:
#                 if all(k in item for k in ["test_name", "value", "unit"]):
#                     try:
#                         item["value"] = float(item["value"])
#                         validated.append(item)
#                     except (ValueError, TypeError):
#                         pass  # skip non-numeric values
#             return validated
#     except json.JSONDecodeError:
#         pass

#     return []  # return empty if parsing fails
import requests
import json
import re

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2:1b"  # Uses ~1.3 GB, smallest model


def call_ollama(prompt: str, max_tokens: int = 1000) -> str:
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,
                    "num_predict": max_tokens
                }
            },
            timeout=120
        )
        return response.json().get("response", "").strip()
    except requests.exceptions.ConnectionError:
        raise Exception("Ollama not running. Run: ollama serve")


def parse_lab_values(raw_text: str) -> list:
    prompt = f"""
You are a medical data parser. Extract all lab test results from the text below.

STRICT RULES:
- Return ONLY a valid JSON array. Nothing else.
- No markdown, no backticks, no explanation.
- Only include rows with actual numeric values.
- Skip section headers like COMPLETE BLOOD COUNT, LIPID PROFILE etc.
- All values must be numbers (float or int)
- Units must be EXACTLY as written in the report (mg/dL, g/dL, %, mIU/L etc)
- NEVER use % as unit for glucose values — use mg/dL
- Normalize test names to full English names

CORRECT OUTPUT FORMAT:
[
  {{"test_name": "Hemoglobin", "value": 13.2, "unit": "g/dL"}},
  {{"test_name": "Fasting Blood Glucose", "value": 108.0, "unit": "mg/dL"}},
  {{"test_name": "HbA1c", "value": 5.9, "unit": "%"}},
  {{"test_name": "Triglycerides", "value": 160.0, "unit": "mg/dL"}}
]

LAB REPORT TEXT:
{raw_text[:3000]}

JSON array only, nothing else:
"""

    response = call_ollama(prompt, max_tokens=800)

    try:
        match = re.search(r'\[.*?\]', response, re.DOTALL)
        if match:
            parsed = json.loads(match.group())
            validated = []
            for item in parsed:
                if all(k in item for k in ["test_name", "value", "unit"]):
                    try:
                        item["value"] = float(item["value"])
                        validated.append(item)
                    except (ValueError, TypeError):
                        pass
            return validated
    except json.JSONDecodeError:
        pass

    return []