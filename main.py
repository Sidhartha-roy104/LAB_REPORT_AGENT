from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import reports, patient

app = FastAPI(title="Health Intelligence API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(patient.router, prefix="/api/patient")
app.include_router(reports.router, prefix="/api/reports")

@app.get("/")
def root():
    return {"status": "Health Agent API running"}