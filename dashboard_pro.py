
import streamlit as st
import requests
import pandas as pd
from pathlib import Path
from datetime import datetime
import altair as alt
import os
# Configuration
st.set_page_config(
    page_title="AI DevOps Assistant",
    page_icon="🚀",
    layout="wide"
)

API_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8002"
).rstrip("/")
REPORT_DIR = Path(
    os.getenv(
        "REPORT_DIR",
        str(Path(__file__).resolve().parent / "rapports")
    )
)

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Recuperation des incidents
def get_incidents():
    response = requests.get(
        f"{API_URL}/incidents",
        timeout=10
    )
    response.raise_for_status()
    return response.json()


# Menu lateral
st.sidebar.title("AI DevOps Assistant")
st.sidebar.caption("AIOps Platform - V2.0")

page = st.sidebar.radio(
     "Navigation",
    [
        "Overview",
        "Report History",
        "RAG Intelligence",
        "Alert Center"
    ]
)

st.sidebar.divider()
st.sidebar.button("🔄 Refresh Data")

# Page RAG Intelligence
if page == "RAG Intelligence":

    st.title("🧠 RAG Intelligence")

    st.caption(
        "Knowledge-driven incident analysis"
    )

    st.divider()

    incident = st.text_area(
        "Incident description",
        placeholder="Example: Kubernetes pod crashed",
        height=120
    )

    if st.button("Analyze with RAG", type="primary"):

        if not incident.strip():
            st.warning("Please enter an incident.")

        else:
            try:
                with st.spinner("Generating RAG analysis..."):

                    response = requests.post(
                        f"{API_URL}/rag/analyze",
                        json={"incident": incident},
                        timeout=360
                    )

                    response.raise_for_status()
                    result = response.json()

                st.success("RAG analysis completed")

                st.subheader("AI Root Cause Analysis")

                st.markdown(result["analysis"])

                st.divider()

                st.subheader("Knowledge Sources")

                for source in result["sources"]:

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Document",
                        source["document"]
                    )

                    col2.metric(
                        "Similarity Score",
                        f'{source["score"]:.4f}'
                    )

            except requests.exceptions.RequestException as error:
                st.error(f"API error: {error}")

            except (KeyError, ValueError, TypeError):
                st.error("Invalid API response")

    st.stop()


# Page historique des rapports
if page == "Report History":

    st.title("📂 Report History")

    st.caption("Archived AI incident reports")

    reports = sorted(
    REPORT_DIR.glob("*.md"),
    key=lambda report: report.stat().st_mtime,
    reverse=True
)

    st.metric("Total Reports", len(reports))

    st.divider()

    if not reports:
        st.info("No reports available.")

    else:
        selected_report = st.selectbox(
            "Select a report",
            reports,
            format_func=lambda report: report.name
        )

        try:
            content = selected_report.read_text(
                encoding="utf-8"
            )

            st.subheader("Report Content")

            st.markdown(content)

            st.download_button(
                label="Download Report",
                data=content,
                file_name=selected_report.name,
                mime="text/markdown"
            )

        except (OSError, UnicodeError) as error:
            st.error(f"Cannot read report: {error}")

    st.stop()

# Interface principale
st.title("🚀 AI DevOps Assistant")
st.caption("Intelligent Incident Management Platform")

st.divider()


# Connexion a FastAPI
try:
    data = get_incidents()
    st.sidebar.success("FastAPI Connected")

except (requests.exceptions.RequestException, ValueError) as error:
    st.sidebar.error("FastAPI Disconnected")
    st.error(f"API connection error: {error}")
    st.stop()


# Indicateurs dynamiques
st.subheader("Infrastructure Overview")

col1, col2, col3, col4 = st.columns(4)


col1.metric(
    "System Status",
    data["statut"],
    border=True
)

col2.metric(
    "Errors",
    data["erreurs"],
    border=True
)

col3.metric(
    "Warnings",
    data["avertissements"],
    border=True
)

col4.metric(
    "Information",
    data["informations"],
    border=True
)

# Etat du systeme
if data["statut"] == "CRITIQUE":
    st.error("Critical incidents detected")

elif data["avertissements"] > 0:
    st.warning("Warnings detected")

else:
    st.success("Infrastructure healthy")

st.divider()


# Graphique dynamique
st.subheader("Incident Distribution")

chart_data = pd.DataFrame({
    "Severity": ["Errors", "Warnings", "Information"],
    "Count": [
        data["erreurs"],
        data["avertissements"],
        data["informations"]
    ]
})



chart = alt.Chart(chart_data).mark_bar(
    cornerRadiusTopLeft=5,
    cornerRadiusTopRight=5
).encode(
    x=alt.X("Severity:N", title="Severity"),
    y=alt.Y("Count:Q", title="Events"),
    color=alt.Color(
        "Severity:N",
        scale=alt.Scale(
            domain=["Errors", "Warnings", "Information"],
            range=["#EF4444", "#F59E0B", "#38BDF8"]
        ),
        legend=None
    ),
    tooltip=["Severity", "Count"]
).properties(height=300)

st.altair_chart(chart, width="stretch")

st.divider()


# Affichage des incidents
st.subheader("Active Incidents")

if data["incidents"]:
    for incident in data["incidents"]:
        st.error(incident)
else:
    st.success("No active incidents")

st.divider()



# Analyse intelligente
st.subheader("🧠 AI Root Cause Analysis")

st.caption(
    "AI-powered incident diagnosis and recommendations"
)

if "ai_report" not in st.session_state:
    st.session_state.ai_report = None

if st.button("Generate AI Report", type="primary"):

    st.session_state.ai_report = None

    with st.spinner("AI is analyzing incidents..."):

        try:
            response = requests.get(
                f"{API_URL}/ai/analyze",
                timeout=360
            )

            response.raise_for_status()

            result = response.json()

            st.session_state.ai_report = result["analyse_ia"]
            timestamp = datetime.now().strftime(
                "%Y-%m-%d_%H-%M-%S_%f"
            )

            report_path = REPORT_DIR / (
                f"dashboard_report_{timestamp}.md"
            )

            report_path.write_text(
                st.session_state.ai_report,
                encoding="utf-8"
            )

            st.success(f"Report saved: {report_path.name}")
            st.success("AI analysis completed")

        except (
            requests.exceptions.RequestException,
            ValueError,
            KeyError
        ) as error:
            st.error(f"AI analysis failed: {error}")


# Affichage du rapport IA
if st.session_state.ai_report:

    st.markdown(st.session_state.ai_report)

    st.download_button(
        label="Download AI Report",
        data=st.session_state.ai_report,
        file_name="ai_incident_report.md",
        mime="text/markdown"
    )

    st.warning(
        "AI recommendations require human validation."
    )
# Alert Center
if page == "Alert Center":

    st.title("🔔 Alert Center")
    st.caption("Intelligent Incident Management")

    try:
        response = requests.get(
            f"{API_URL}/alerts",
            timeout=10
        )

        response.raise_for_status()
        alerts = response.json()["alerts"]

        open_alerts = [
            a for a in alerts
            if a["state"] in ("OPEN", "ACKNOWLEDGED", "IN_PROGRESS")
        ]

        resolved_alerts = [
            a for a in alerts
            if a["state"] == "RESOLVED"
        ]

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Alerts", len(alerts))
        col2.metric("Active Alerts", len(open_alerts))
        col3.metric("Resolved", len(resolved_alerts))
        # Incident Performance Metrics
        try:
            metrics_response = requests.get(
                f"{API_URL}/alerts/metrics",
                timeout=10
            )
            metrics_response.raise_for_status()
            metrics = metrics_response.json()["metrics"]

            mtta = metrics.get("mtta_seconds")
            mttr = metrics.get("mttr_seconds")

            st.subheader("Incident Performance Metrics")

            m1, m2 = st.columns(2)

            m1.metric(
                "MTTA",
                f"{mtta / 60:.2f} min" if mtta is not None else "N/A"
            )

            m2.metric(
                "MTTR",
                f"{mttr / 60:.2f} min" if mttr is not None else "N/A"
            )

        except requests.RequestException:
            st.warning("Incident metrics unavailable")
        st.divider()

        if not alerts:
            st.info("No alerts available")

        for alert in alerts:

            with st.expander(
                f"🚨 #{alert['id']} - {alert['subject']}"
            ):
                st.write("Date:", alert["date"])
                st.write("Status:", alert["status"])
                st.write("State:", alert["state"])
                st.write(
                    "Incidents:",
                    alert["total_incidents"]
                )

                st.divider()
                st.markdown(alert["message"])
                actions = {
                "OPEN": [
                    ("Acknowledge", "ACKNOWLEDGED"),
                    ("Resolve Alert", "RESOLVED")
                ],
                "ACKNOWLEDGED": [
                    ("Start Investigation", "IN_PROGRESS"),
                    ("Resolve Alert", "RESOLVED")
                ],
                "IN_PROGRESS": [
                    ("Resolve Alert", "RESOLVED")
                ],
                "RESOLVED": []
            }

                for label, new_state in actions.get(alert["state"], []):

                    if st.button(
                        label,
                        key=f"{new_state}_{alert['id']}"
                    ):
                        try:
                            result = requests.put(
                                f"{API_URL}/alerts/{alert['id']}/state",
                                json={"state": new_state},
                                timeout=10
                            )

                            result.raise_for_status()
                            st.rerun()

                        except requests.RequestException as e:
                            st.error(f"Error: {e}")
    except Exception as e:
        st.error(f"Error loading alerts: {e}")