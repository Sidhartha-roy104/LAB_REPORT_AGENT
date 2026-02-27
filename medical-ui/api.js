// ── MediVault API Configuration ─────────────────────────────────────────────
const API_BASE = 'http://127.0.0.1:8000/api';

// ── Session helpers ──────────────────────────────────────────────────────────
const Session = {
    save(patient) { localStorage.setItem('mv_patient', JSON.stringify(patient)); },
    get() { try { return JSON.parse(localStorage.getItem('mv_patient')); } catch { return null; } },
    clear() { localStorage.removeItem('mv_patient'); localStorage.removeItem('mv_last_report'); },
    saveReport(r) { localStorage.setItem('mv_last_report', JSON.stringify(r)); },
    getReport() { try { return JSON.parse(localStorage.getItem('mv_last_report')); } catch { return null; } },
};

// ── API Calls ────────────────────────────────────────────────────────────────
const API = {
    async createPatient(data) {
        const r = await fetch(`${API_BASE}/patient/create`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (!r.ok) throw new Error(await r.text());
        return r.json();
    },

    async getPatient(patientId) {
        const r = await fetch(`${API_BASE}/patient/${patientId}`);
        if (!r.ok) throw new Error('Patient not found');
        return r.json();
    },

    async uploadReport(patientId, file, reportDate) {
        const form = new FormData();
        form.append('file', file);
        const url = `${API_BASE}/reports/upload/${patientId}?report_date=${reportDate}`;
        const r = await fetch(url, { method: 'POST', body: form });
        if (!r.ok) throw new Error(await r.text());
        return r.json();
    },

    async getHistory(patientId) {
        const r = await fetch(`${API_BASE}/reports/history/${patientId}`);
        return r.json();
    },

    async getTrends(patientId) {
        const r = await fetch(`${API_BASE}/reports/trends/${patientId}`);
        return r.json();
    },

    exportUrl(patientId) {
        return `${API_BASE}/reports/export/${patientId}`;
    }
};

// ── Guard: redirect to login if no session ───────────────────────────────────
function requireAuth() {
    if (!Session.get()) {
        window.location.href = 'login.html';
        return false;
    }
    return true;
}
