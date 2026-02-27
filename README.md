# 🧬 HealthIQ — Longitudinal Health Intelligence System

> **Your personal health memory.** HealthIQ doesn't just read one lab report — it remembers every report you've ever uploaded, tracks how your health changes over time, and catches patterns before they become crises. Fully offline. Completely private.

---

## 🎯 The Problem We're Solving

Every year, millions of Indians get lab reports they don't understand.

- The doctor has 5 minutes. The report has 20 values.
- Reports are scattered across phones, WhatsApp chats, clinic visits.
- Nobody is watching whether your HbA1c has been silently rising for 8 months.
- Sending reports to ChatGPT means your private health data goes to a cloud server.

**HealthIQ fixes all of this — locally, privately, intelligently.**

---

## 🧠 What Makes HealthIQ Different

| Feature | ChatGPT / Other Tools | HealthIQ |
|---|---|---|
| Read PDF directly | ❌ Manual copy-paste | ✅ Automatic extraction |
| Remember past reports | ❌ No memory | ✅ Full history per patient |
| Detect worsening trends | ❌ One report at a time | ✅ Tracks across months |
| Know patient conditions | ❌ No context | ✅ Personalised per profile |
| Recommend specialists | ❌ Generic advice | ✅ Specific doctor + urgency |
| Works offline | ❌ Needs internet | ✅ 100% local via Ollama |
| Data privacy | ❌ Sent to cloud | ✅ Never leaves your device |
| Downloadable PDF report | ❌ | ✅ Professional export |

---

## 🚀 Core Features

### 📋 Patient Profiles
Create a persistent health profile with chronic conditions, known allergies, blood group, and medications. Every report is stored under your unique Patient ID and analysed in the context of your personal health history.

### 📄 Universal PDF Support
Upload lab reports from **Apollo**, **Thyrocare**, **SRL**, **Dr. Lal PathLabs**, government hospitals, or any standard diagnostic lab. Different formats, different layouts — the AI handles all of them.

### 🔬 6-Step AI Pipeline
Every uploaded report goes through a fully automated pipeline:

```
PDF Upload
    │
    ▼
① PDFPlumber      — Extracts raw text and tables from PDF
    │
    ▼
② Llama3 (Ollama) — Parses values into structured JSON
    │
    ▼
③ Benchmark Engine — Flags abnormal values using ICMR + WHO ranges
    │
    ▼
④ Llama3          — Generates plain English health summary
    │
    ▼
⑤ Llama3          — Generates personalised health suggestions
    │
    ▼
⑥ Llama3          — Recommends specialists with urgency levels
    │
    ▼
MongoDB + PDF Export
```

### 📈 Longitudinal Trend Tracking
This is the feature no other tool has. Upload reports from January, April, and August — HealthIQ plots your HbA1c, cholesterol, hemoglobin, and every other tracked value over time. See exactly when your health started declining and how fast.

```
HbA1c over 8 months:
Jan 2024 → 5.9%   (Pre-diabetic)
Apr 2024 → 6.4%   (Worsening ↑)
Aug 2024 → 6.8%   (Approaching diabetic ↑↑)
```

Without trend tracking, each report looks "not that bad." Together, they tell a very different story.

### 👨‍⚕️ Specialist Recommendations
Based on your abnormal values, HealthIQ recommends which type of doctor to see and how urgently — Diabetologist, Cardiologist, Nephrologist, Hematologist, Hepatologist, Endocrinologist, and more. Each recommendation includes a plain-language reason and a suggested timeframe.

### 📥 Professional PDF Export
Every analysis generates a downloadable PDF report — formatted for clarity, ready to take to a clinic. Includes the AI summary, all abnormal values with explanations, health suggestions, doctor questions, and specialist recommendations.

---

## 🏥 Medical Benchmark Sources

All reference ranges are validated against:

- **ICMR** (Indian Council of Medical Research) — [icmr.gov.in](https://www.icmr.gov.in)
- **ICMR National Essential Diagnostics List 2025** — India-specific lab standards
- **Apollo-ICMR Multicentric Study** — Reference intervals established from 10,665 Indian patients across Hyderabad, Delhi, Chennai, and Ahmedabad ([PMC4062657](https://pmc.ncbi.nlm.nih.gov/articles/PMC4062657/))
- **ABIM Laboratory Reference Ranges** — International gold standard

> Indian reference ranges differ from Western standards due to differences in nutrition and population characteristics. HealthIQ uses Indian-specific values wherever established data exists.

---

## 🛠️ Technology Stack

```
AI Engine      →  Llama3 (via Ollama) — runs 100% locally
Frontend       →  Streamlit
Backend API    →  FastAPI
Database       →  MongoDB
PDF Extraction →  PDFPlumber
PDF Export     →  FPDF2
Trend Charts   →  Plotly
Data Layer     →  Pandas
```

---

## 📁 Project Structure

```
health-agent-backend/
│
├── app.py                        # Streamlit frontend UI
├── main.py                       # FastAPI server entry point
├── requirements.txt              # Python dependencies
│
├── services/
│   ├── pdf_parser.py             # Step 1: PDF text extraction
│   ├── normalizer.py             # Step 2: Ollama value parsing
│   ├── benchmark_checker.py      # Step 3: Abnormal value flagging
│   ├── summarizer.py             # Steps 4–6: AI summary, suggestions, doctors
│   └── exporter.py               # PDF report generation
│
├── database/
│   └── mongo.py                  # MongoDB: patients, reports, trends
│
├── routes/
│   ├── reports.py                # POST /api/reports/upload/{patient_id}
│   └── patient.py                # POST /api/patient/create, GET /api/patient/{id}
│
└── sample_reports/               # Sample lab PDFs for testing
    ├── ravi_kumar_jan2024.pdf
    ├── ravi_kumar_apr2024.pdf
    └── ravi_kumar_aug2024.pdf
```

---

## ⚙️ Setup & Installation

### Prerequisites

- Python 3.10+
- MongoDB (local) — [mongodb.com/try/download](https://www.mongodb.com/try/download/community)
- Ollama — [ollama.com/download](https://ollama.com/download)

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/lab_assistance.git
cd lab_assistance
```

### 2. Create Virtual Environment

```bash
python -m venv lab_env

# Windows
lab_env\Scripts\activate

# Mac/Linux
source lab_env/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Pull the AI Model

```bash
ollama pull llama3:latest
```

### 5. Start MongoDB

Make sure MongoDB is running locally on port `27017`. You can verify with:

```bash
mongosh
```

### 6. Run the App

```bash
# Streamlit frontend
streamlit run app.py

# OR FastAPI backend only
uvicorn main:app --reload --port 8000
```

Open your browser at `http://localhost:8501`

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/patient/create` | Create new patient profile |
| `GET` | `/api/patient/{patient_id}` | Get patient by ID |
| `POST` | `/api/reports/upload/{patient_id}` | Upload and analyze PDF |
| `GET` | `/api/reports/history/{patient_id}` | Get all reports for patient |
| `GET` | `/api/reports/trends/{patient_id}` | Get trend data across reports |

Full interactive API docs at `http://localhost:8000/docs`

---

## 🧪 Test the Pipeline

```bash
# Generate sample lab reports
python generate_sample_reports.py

# Run end-to-end pipeline test
python quick_test.py
```

Expected output:
```
Step 1: ✅ Extracted 1675 characters
Step 2: ✅ Parsed 12 lab values
Step 3: ✅ Found 5 abnormal, 7 normal
Step 4: ✅ Summary generated
Step 5: ✅ Suggestions generated
Step 6: ✅ Doctor recommendations ready
```

---

## 🔒 Privacy Architecture

```
Your device
┌─────────────────────────────────────────────┐
│                                             │
│   PDF  →  PDFPlumber  →  Llama3 (Ollama)   │
│                              ↓              │
│                           MongoDB           │
│                              ↓              │
│                        Streamlit UI         │
│                                             │
└─────────────────────────────────────────────┘
         ← Zero data leaves this box →
```

No API keys. No cloud models. No telemetry. Your health data stays on your device.

---

## 🗺️ Roadmap

- [ ] React frontend (currently Streamlit)
- [ ] Multi-language support (Telugu, Hindi)
- [ ] OCR support for scanned/image PDFs
- [ ] WhatsApp integration for report upload
- [ ] Medication interaction warnings
- [ ] Export to Google Health / Apple Health

---

## ⚕️ Disclaimer

HealthIQ is designed for **health awareness and education only**. It is not a substitute for professional medical advice, diagnosis, or treatment. Always consult a qualified doctor before making any health decisions. Reference ranges are approximate and may vary based on individual factors and lab methodology.

---

## 👥 Team

Built in 24 hours at a hackathon.

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

<div align="center">
<b>HealthIQ</b> — Because your health history shouldn't live in a WhatsApp chat.
</div>