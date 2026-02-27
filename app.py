import streamlit as st
import sys, os
from datetime import datetime, date

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.pdf_parser        import extract_text_from_pdf
from services.normalizer        import parse_lab_values
from services.benchmark_checker import flag_abnormal_values
from services.summarizer        import (generate_plain_summary,
                                        generate_health_suggestions,
                                        recommend_doctors)
from services.exporter          import export_health_report
from database.mongo             import (create_patient, get_patient,
                                        save_report, get_reports,
                                        get_trends)

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Health Intelligence Agent",
    page_icon="🏥",
    layout="wide"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #f8faff; }
    .stButton>button {
        background-color: #1a56db;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: 600;
    }
    .stButton>button:hover { background-color: #1e40af; }
    div[data-testid="metric-container"] {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)

# ── Session State ─────────────────────────────────────────────────────────────
if "patient"   not in st.session_state: st.session_state.patient   = None
if "results"   not in st.session_state: st.session_state.results   = None
if "pdf_bytes" not in st.session_state: st.session_state.pdf_bytes = None

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="background:linear-gradient(135deg,#1a56db,#1e40af);
            padding:24px 28px; border-radius:16px; margin-bottom:24px">
    <h1 style="color:white;margin:0;font-size:1.8em">
        🏥 Health Intelligence Agent
    </h1>
    <p style="color:#bfdbfe;margin:6px 0 0 0">
        Upload your lab report — get instant AI-powered health insights
    </p>
    <p style="color:#93c5fd; font-size:0.8em; margin:4px 0 0 0">
        🔒 Runs locally | 📡 No data sent to internet |
        Powered by Llama3 via Ollama
    </p>
</div>
""", unsafe_allow_html=True)

# ═════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("### 👤 Patient Profile")

    mode = st.radio(
        "Select Mode",
        ["Create New Profile", "Login with Patient ID"],
        horizontal=True
    )

    if mode == "Create New Profile":
        with st.form("create_profile"):
            name        = st.text_input("Full Name*", placeholder="Ravi Kumar")
            col1, col2  = st.columns(2)
            age         = col1.number_input("Age*", 1, 120, 45)
            gender      = col2.selectbox("Gender", ["Male", "Female", "Other"])
            blood_group = st.selectbox(
                "Blood Group",
                ["A+","A-","B+","B-","AB+","AB-","O+","O-","Unknown"]
            )
            conditions  = st.multiselect(
                "Chronic Conditions",
                ["Diabetes","Hypertension","Thyroid",
                 "Asthma","Heart Disease","Kidney Disease"]
            )
            allergies   = st.text_input(
                "Known Allergies",
                placeholder="e.g. Penicillin, Sulfa drugs"
            )
            submitted   = st.form_submit_button(
                "Create Profile", use_container_width=True
            )

            if submitted and name:
                patient = create_patient({
                    "name":               name,
                    "age":                age,
                    "gender":             gender,
                    "blood_group":        blood_group,
                    "chronic_conditions": conditions,
                    "allergies":          [{"name": a.strip()}
                                           for a in allergies.split(",")
                                           if a.strip()]
                })
                st.session_state.patient = patient
                st.success("✅ Profile created!")
                st.info(f"Your Patient ID:\n**{patient['patient_id']}**")
                st.balloons()

    else:
        patient_id = st.text_input(
            "Enter Patient ID",
            placeholder="PAT-RAV-2024-XXXX"
        )
        if st.button("Login", use_container_width=True):
            patient = get_patient(patient_id.upper())
            if patient:
                st.session_state.patient = patient
                st.success(f"Welcome back, **{patient['name']}**!")
            else:
                st.error("Patient ID not found.")

    # Show logged in patient info
    if st.session_state.patient:
        p = st.session_state.patient
        st.divider()
        st.markdown(f"""
<div style="background:#eff6ff; padding:12px;
            border-radius:10px; border:1px solid #bfdbfe">
    <p style="margin:0; font-weight:bold; color:#1e40af">{p['name']}</p>
    <p style="margin:2px 0; font-size:0.8em; color:#6b7280">
        ID: {p['patient_id']}
    </p>
    <p style="margin:2px 0; font-size:0.8em; color:#6b7280">
        Age: {p['age']} | {p['blood_group']}
    </p>
</div>
""", unsafe_allow_html=True)

        if p.get("allergies"):
            st.error(
                "⚠️ Allergies: " +
                ", ".join([a.get("name", "") for a in p["allergies"]])
            )

        if st.button("Logout", use_container_width=True):
            st.session_state.patient   = None
            st.session_state.results   = None
            st.session_state.pdf_bytes = None
            st.rerun()

# ═════════════════════════════════════════════════════════════════════════════
# MAIN AREA
# ═════════════════════════════════════════════════════════════════════════════
if not st.session_state.patient:
    col1, col2, col3 = st.columns(3)
    for col, icon, title, desc in [
        (col1, "📄", "Upload PDF",     "Any lab report from Apollo, Thyrocare, SRL"),
        (col2, "🧠", "AI Analysis",    "Instant plain language explanation"),
        (col3, "📈", "Track Trends",   "Monitor health across multiple reports")
    ]:
        with col:
            st.markdown(f"""
<div style="background:white; border:1px solid #e5e7eb;
            border-radius:12px; padding:24px; text-align:center">
    <p style="font-size:2.5em; margin:0">{icon}</p>
    <p style="font-weight:bold; margin:8px 0 4px 0">{title}</p>
    <p style="font-size:0.85em; color:#6b7280; margin:0">{desc}</p>
</div>
""", unsafe_allow_html=True)
    st.info("👈 Create a profile or login with your Patient ID to get started")

else:
    tab1, tab2, tab3 = st.tabs(
        ["📄 Upload & Analyze", "📈 Health Trends", "📋 Report History"]
    )

    # ═══════════════════════════════════════════════════════════════════════
    # TAB 1 — Upload & Analyze
    # ═══════════════════════════════════════════════════════════════════════
    with tab1:
        col_upload, col_results = st.columns([1, 1.5])

        with col_upload:
            st.subheader("Upload Lab Report")
            report_date   = st.date_input("Report Date", value=date.today())
            uploaded_file = st.file_uploader("Choose PDF", type=["pdf"])

            if uploaded_file:
                st.success(f"✅ {uploaded_file.name}")

                if st.button("🔬 Analyze Now",
                             type="primary",
                             use_container_width=True):
                    p = st.session_state.patient

                    with st.status("🤖 Running AI Pipeline...",
                                   expanded=True) as status:

                        st.write("📄 Step 1: Reading PDF...")
                        raw_text = extract_text_from_pdf(uploaded_file.read())
                        st.write(f"✅ Extracted {len(raw_text)} characters")

                        st.write("🤖 Step 2: Parsing values (30-60s)...")
                        values = parse_lab_values(raw_text)
                        st.write(f"✅ Parsed {len(values)} values")

                        st.write("🔍 Step 3: Checking benchmarks...")
                        flagged  = flag_abnormal_values(values)
                        abnormal = [v for v in flagged
                                    if v["status"] != "normal"]
                        st.write(f"✅ {len(abnormal)} abnormal found")

                        st.write("🧠 Step 4: Generating summary (60-90s)...")
                        context = {
                            "age":        p.get("age"),
                            "conditions": p.get("chronic_conditions", []),
                            "name":       p.get("name")
                        }
                        summary = generate_plain_summary(flagged, context)
                        st.write("✅ Summary ready")

                        st.write("💡 Step 5: Health suggestions...")
                        suggestions = generate_health_suggestions(
                            flagged, context
                        )
                        st.write("✅ Suggestions ready")

                        st.write("👨‍⚕️ Step 6: Recommending doctors...")
                        doctor_recs = recommend_doctors(flagged, context)
                        st.write("✅ Doctor recommendations ready")

                        # Save to MongoDB
                        save_report(p["patient_id"], {
                            "report_date":     str(report_date),
                            "filename":        uploaded_file.name,
                            "all_values":      flagged,
                            "abnormal_values": abnormal,
                            "summary":         summary,
                            "suggestions":     suggestions,
                            "doctor_recs":     doctor_recs
                        })

                        # Generate PDF export
                        pdf_bytes = export_health_report(
                            p, flagged, summary, suggestions, doctor_recs
                        )

                        st.session_state.results = {
                            "flagged":     flagged,
                            "abnormal":    abnormal,
                            "summary":     summary,
                            "suggestions": suggestions,
                            "doctor_recs": doctor_recs
                        }
                        st.session_state.pdf_bytes = pdf_bytes

                        status.update(
                            label="✅ Analysis Complete!",
                            state="complete"
                        )

        # ── Results Column ────────────────────────────────────────────────────
        with col_results:
            if st.session_state.results:
                r = st.session_state.results

                # Metrics
                flagged  = r["flagged"]
                abnormal = r["abnormal"]
                normal   = [v for v in flagged if v["status"] == "normal"]

                c1, c2, c3 = st.columns(3)
                c1.metric("Total Tests", len(flagged))
                c2.metric("🔴 Abnormal",  len(abnormal))
                c3.metric("✅ Normal",    len(normal))

                # Download PDF button
                if st.session_state.pdf_bytes:
                    st.download_button(
                        label="📥 Download Full Report PDF",
                        data=st.session_state.pdf_bytes,
                        file_name=(
                            f"health_report_"
                            f"{st.session_state.patient['patient_id']}"
                            f"_{date.today()}.pdf"
                        ),
                        mime="application/pdf",
                        use_container_width=True
                    )

                st.divider()

                # AI Summary
                st.subheader("🧠 AI Health Summary")
                st.info(r["summary"])

                st.divider()

                # Abnormal values
                if abnormal:
                    st.subheader("⚠️ Abnormal Values")
                    for v in abnormal:
                        color  = ("#fee2e2" if v["status"] == "high"
                                  else "#fff3cd")
                        border = ("#dc2626" if v["status"] == "high"
                                  else "#d97706")
                        badge  = ("🔴 HIGH" if v["status"] == "high"
                                  else "🟡 LOW")
                        st.markdown(f"""
<div style="background:{color}; border-left:4px solid {border};
            padding:12px; border-radius:8px; margin-bottom:10px">
    <b>{v['test_name']}</b>
    <span style="float:right;color:{border};font-weight:bold">
        {badge}
    </span><br>
    <span style="font-size:1.5em;font-weight:bold;color:{border}">
        {v['value']}
        <span style="font-size:0.6em">{v['unit']}</span>
    </span><br>
    <span style="font-size:0.85em;color:#555">{v['explanation']}</span>
</div>
""", unsafe_allow_html=True)

                # Normal values
                with st.expander("✅ View Normal Values"):
                    cols = st.columns(3)
                    for i, v in enumerate(normal):
                        with cols[i % 3]:
                            st.markdown(f"""
<div style="background:#f0fdf4; border:1px solid #86efac;
            padding:10px; border-radius:8px; text-align:center;
            margin-bottom:8px">
    <p style="margin:0;font-size:0.8em;color:#555">{v['test_name']}</p>
    <p style="margin:0;font-size:1.3em;font-weight:bold;color:#16a34a">
        {v['value']}
        <span style="font-size:0.6em">{v['unit']}</span>
    </p>
</div>
""", unsafe_allow_html=True)

                st.divider()

                # Health Suggestions
                st.subheader("💡 Health Suggestions")
                sugg = r["suggestions"]

                for alert in sugg.get("alerts", []):
                    st.error(f"🚨 **{alert['title']}** — {alert['message']}")

                icons = {
                    "diet":      "🥗",
                    "exercise":  "🏃",
                    "medication":"💊",
                    "followup":  "🏥",
                    "lifestyle": "🌱",
                    "warning":   "⚠️"
                }
                suggestions_list = sugg.get("suggestions", [])
                if suggestions_list:
                    cols = st.columns(min(len(suggestions_list), 3))
                    for i, s in enumerate(suggestions_list):
                        with cols[i % 3]:
                            st.markdown(f"""
<div style="background:#eff6ff; border:1px solid #bfdbfe;
            padding:14px; border-radius:10px; height:100%">
    <p style="font-size:1.5em;margin:0">
        {icons.get(s['category'], '💡')}
    </p>
    <p style="font-weight:bold;margin:4px 0;text-transform:capitalize">
        {s['category']}
    </p>
    <span style="background:{'#fee2e2' if s['priority']=='high' else '#fef9c3'};
                 color:{'#dc2626' if s['priority']=='high' else '#92400e'};
                 padding:2px 8px; border-radius:20px; font-size:0.75em">
        {s['priority']} priority
    </span>
    <p style="font-size:0.85em;color:#555;margin:8px 0 0 0">
        {s['message']}
    </p>
</div>
""", unsafe_allow_html=True)

                if sugg.get("doctor_questions"):
                    st.markdown("**🩺 Questions to Ask Your Doctor:**")
                    for i, q in enumerate(sugg["doctor_questions"], 1):
                        st.markdown(f"**{i}.** {q}")

                st.divider()

                # Doctor Recommendations
                st.subheader("👨‍⚕️ Recommended Doctors")
                urgency_map = {
                    "high":   ("#fee2e2", "#dc2626", "🔴 Urgent"),
                    "medium": ("#fff3cd", "#d97706", "🟡 Soon"),
                    "low":    ("#f0fdf4", "#16a34a", "🟢 Routine")
                }

                primary = r["doctor_recs"].get("primary", {})
                if primary:
                    u = primary.get("urgency", "medium")
                    bg, border, badge = urgency_map.get(u, urgency_map["medium"])
                    st.markdown(f"""
<div style="background:{bg}; border-left:5px solid {border};
            padding:16px; border-radius:10px; margin-bottom:12px">
    <b style="font-size:1.05em">
        👨‍⚕️ {primary.get('specialist', '')}
    </b>
    <span style="float:right; background:{border}; color:white;
                 padding:2px 10px; border-radius:20px;
                 font-size:0.8em">{badge}</span><br>
    <p style="margin:6px 0 4px 0">{primary.get('reason', '')}</p>
    <p style="margin:0;font-size:0.85em;color:#6b7280">
        🕐 {primary.get('urgency_label', '')}
    </p>
</div>
""", unsafe_allow_html=True)

                specialists = r["doctor_recs"].get("specialists", [])
                if specialists:
                    cols = st.columns(min(len(specialists), 3))
                    for i, s in enumerate(specialists):
                        u = s.get("urgency", "medium")
                        bg, border, badge = urgency_map.get(
                            u, urgency_map["medium"]
                        )
                        with cols[i % 3]:
                            st.markdown(f"""
<div style="background:{bg}; border:1px solid {border};
            padding:12px; border-radius:10px; margin-bottom:8px">
    <p style="font-weight:bold;margin:0">
        🩺 {s.get('specialist', '')}
    </p>
    <p style="font-size:0.82em;color:#555;margin:4px 0">
        {s.get('reason', '')}
    </p>
    <p style="font-size:0.8em;color:{border};margin:0;font-weight:bold">
        🕐 {s.get('urgency_label', '')}
    </p>
</div>
""", unsafe_allow_html=True)

                st.info(
                    "💡 Find specialists on **Practo**, **Apollo 24/7**, "
                    "or **AIIMS OPD** for government hospitals"
                )

    # ═══════════════════════════════════════════════════════════════════════
    # TAB 2 — Health Trends
    # ═══════════════════════════════════════════════════════════════════════
    with tab2:
        st.subheader("📈 Health Trends")
        trends = get_trends(st.session_state.patient["patient_id"])

        if not trends:
            st.info("Upload at least 2 lab reports to see trends here.")
        else:
            import plotly.graph_objects as go
            cols = st.columns(2)
            for idx, (test, points) in enumerate(trends.items()):
                dates     = [p["date"]  for p in points]
                values    = [p["value"] for p in points]
                worsening = values[-1] > values[0]
                direction = "📈 Worsening" if worsening else "📉 Improving"
                color     = "#dc2626"     if worsening else "#16a34a"

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=dates, y=values,
                    mode="lines+markers",
                    line=dict(color=color, width=2.5),
                    marker=dict(size=8)
                ))
                fig.update_layout(
                    title=f"{test} - {direction}",
                    height=220,
                    margin=dict(t=40, b=20, l=20, r=20),
                    paper_bgcolor="white",
                    plot_bgcolor="#f8faff"
                )
                with cols[idx % 2]:
                    st.plotly_chart(fig, use_container_width=True)

    # ═══════════════════════════════════════════════════════════════════════
    # TAB 3 — Report History
    # ═══════════════════════════════════════════════════════════════════════
    with tab3:
        st.subheader("📋 Report History")
        reports = get_reports(st.session_state.patient["patient_id"])

        if not reports:
            st.info("No reports uploaded yet.")
        else:
            for r in reversed(reports):
                abn_count = len(r.get("abnormal_values", []))
                with st.expander(
                    f"📄 {r['filename']} — {r['report_date']} "
                    f"| {abn_count} abnormal values"
                ):
                    st.info(r["summary"])
                    abn = r.get("abnormal_values", [])
                    if abn:
                        st.error(
                            "Abnormal: " +
                            ", ".join([
                                f"{v['test_name']} ({v['value']})"
                                for v in abn
                            ])
                        )

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; padding:20px; color:#9ca3af;
            font-size:0.8em; margin-top:40px">
    Health Intelligence Agent | For awareness only |
    Not a substitute for professional medical advice
</div>
""", unsafe_allow_html=True)