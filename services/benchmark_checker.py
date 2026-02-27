# Medical reference ranges database
# Format: key → {min, max, unit, low_msg, high_msg}

BENCHMARKS = {
    "hemoglobin": {
        "min": 13.5, "max": 17.5, "unit": "g/dL",
        "low_msg": "Low hemoglobin suggests anemia. "
                   "Common causes: iron deficiency, poor diet, blood loss.",
        "high_msg": "High hemoglobin may indicate dehydration or blood disorders."
    },
    "hba1c": {
        "min": None, "max": 5.7, "unit": "%",
        "low_msg": None,
        "high_msg": "HbA1c reflects your average blood sugar over 3 months. "
                    "5.7-6.4% is pre-diabetic range. Above 6.5% is diabetic."
    },
    "fasting blood glucose": {
        "min": 70, "max": 100, "unit": "mg/dL",
        "low_msg": "Low fasting glucose (below 70) can cause dizziness and weakness.",
        "high_msg": "High fasting glucose indicates poor blood sugar control. "
                    "100-125 is pre-diabetic. Above 126 is diabetic."
    },
    "post prandial glucose": {
        "min": None, "max": 140, "unit": "mg/dL",
        "low_msg": None,
        "high_msg": "High post-meal glucose suggests your body struggles to "
                    "process sugar after eating."
    },
    "total cholesterol": {
        "min": None, "max": 200, "unit": "mg/dL",
        "low_msg": None,
        "high_msg": "High total cholesterol increases risk of heart disease and stroke."
    },
    "ldl cholesterol": {
        "min": None, "max": 130, "unit": "mg/dL",
        "low_msg": None,
        "high_msg": "LDL is 'bad cholesterol'. High levels cause plaque "
                    "buildup in arteries, raising heart attack risk."
    },
    "hdl cholesterol": {
        "min": 40, "max": None, "unit": "mg/dL",
        "low_msg": "HDL is 'good cholesterol'. Low levels increase risk of heart disease.",
        "high_msg": None
    },
    "triglycerides": {
        "min": None, "max": 150, "unit": "mg/dL",
        "low_msg": None,
        "high_msg": "High triglycerides are linked to fatty diet, obesity, "
                    "diabetes risk and heart disease."
    },
    "serum creatinine": {
        "min": 0.6, "max": 1.2, "unit": "mg/dL",
        "low_msg": "Low creatinine may indicate low muscle mass.",
        "high_msg": "High creatinine suggests kidneys may not be filtering "
                    "blood properly. Needs monitoring."
    },
    "blood urea": {
        "min": 15, "max": 40, "unit": "mg/dL",
        "low_msg": "Low blood urea may indicate liver issues or low protein diet.",
        "high_msg": "High blood urea can indicate kidney stress or dehydration."
    },
    "uric acid": {
        "min": 3.5, "max": 7.2, "unit": "mg/dL",
        "low_msg": None,
        "high_msg": "High uric acid can cause gout (joint pain) and kidney stones."
    },
    "tsh": {
        "min": 0.4, "max": 4.0, "unit": "mIU/L",
        "low_msg": "Low TSH indicates hyperthyroidism — overactive thyroid. "
                   "Symptoms: weight loss, anxiety, fast heartbeat.",
        "high_msg": "High TSH indicates hypothyroidism — underactive thyroid. "
                    "Symptoms: fatigue, weight gain, feeling cold."
    },
    "sgpt (alt)": {
        "min": None, "max": 40, "unit": "U/L",
        "low_msg": None,
        "high_msg": "Elevated SGPT/ALT indicates liver stress. "
                    "Possible causes: fatty liver, alcohol, medications."
    },
    "sgot (ast)": {
        "min": None, "max": 40, "unit": "U/L",
        "low_msg": None,
        "high_msg": "Elevated SGOT/AST can indicate liver damage or muscle issues."
    },
    "total bilirubin": {
        "min": 0.2, "max": 1.2, "unit": "mg/dL",
        "low_msg": None,
        "high_msg": "High bilirubin can cause jaundice (yellowing of skin/eyes). "
                    "May indicate liver or bile duct issues."
    },
    "wbc count": {
        "min": 4000, "max": 11000, "unit": "cells/cmm",
        "low_msg": "Low WBC means reduced immunity — higher infection risk.",
        "high_msg": "High WBC indicates your body is fighting an infection "
                    "or inflammation."
    },
    "platelet count": {
        "min": 1.5, "max": 4.0, "unit": "lakh/cmm",
        "low_msg": "Low platelets can cause excessive bleeding. Needs attention.",
        "high_msg": "High platelets may increase blood clot risk."
    },
}


def flag_abnormal_values(parsed_values: list[dict]) -> list[dict]:
    """
    Compare each parsed lab value against benchmarks.
    Returns enriched list with status and explanation added.
    """
    results = []

    for item in parsed_values:
        test_name = item["test_name"]
        value = item["value"]
        unit = item.get("unit", "")

        # Try to find benchmark — normalize key for matching
        key = test_name.lower().strip()
        benchmark = BENCHMARKS.get(key)

        status = "normal"
        explanation = f"{test_name} is within the normal range. No action needed."

        if benchmark:
            max_val = benchmark.get("max")
            min_val = benchmark.get("min")

            if max_val is not None and isinstance(value, (int, float)):
                if value > max_val:
                    status = "high"
                    explanation = benchmark.get("high_msg") or \
                                  f"{test_name} is above normal range (max: {max_val})."

            if min_val is not None and isinstance(value, (int, float)):
                if value < min_val:
                    status = "low"
                    explanation = benchmark.get("low_msg") or \
                                  f"{test_name} is below normal range (min: {min_val})."

        results.append({
            "test_name": test_name,
            "value": value,
            "unit": unit,
            "status": status,
            "explanation": explanation,
            "reference_min": benchmark.get("min") if benchmark else None,
            "reference_max": benchmark.get("max") if benchmark else None,
        })

    return results