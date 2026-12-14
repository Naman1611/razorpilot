
import os
import json
import requests
import streamlit as st
import pandas as pd

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="RazorPilot | Payment Intelligence",
    page_icon="💳",
    layout="wide",
)


# --------------------------------------------------
# RAZORPILOT DARK FINTECH STYLING
# --------------------------------------------------

st.markdown("""
<style>

/* Main application */
.stApp {
    background-color: #0B1120;
    color: #E5E7EB;
}

/* Main title */
h1 {
    color: #F8FAFC !important;
    font-weight: 800 !important;
    letter-spacing: -1px;
}

/* Section headings */
h2, h3 {
    color: #E2E8F0 !important;
    font-weight: 700 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #111B2E;
    border-right: 1px solid #263449;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #151F32;
    border: 1px solid #263449;
    padding: 20px;
    border-radius: 12px;
}

/* Metric labels */
[data-testid="stMetricLabel"] {
    color: #94A3B8 !important;
}

/* Metric values */
[data-testid="stMetricValue"] {
    color: #F8FAFC !important;
    font-weight: 700;
}

/* Buttons */
.stButton > button {
    background-color: #2563EB;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 20px;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover {
    background-color: #1D4ED8;
    color: white;
    border: none;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    border: 1px solid #263449;
    border-radius: 10px;
}

/* Dividers */
hr {
    border-color: #263449 !important;
}

/* Success messages */
[data-testid="stAlert"] {
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("💳 RazorPilot")
st.sidebar.caption("Payment Intelligence Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Payment Analytics",
        "Incident Management",
        "Incident Investigation",
        "AI Assistant",
    ],
)

st.sidebar.divider()
st.sidebar.caption("AI-Powered Payment Operations")

st.title("💳 RazorPilot")
st.caption(f"Payment Operations | {page}")
st.divider()

# --------------------------------------------------
# API FUNCTIONS
# --------------------------------------------------

@st.cache_data(ttl=30)
def get_payment_summary():
    response = requests.get(
        f"{API_URL}/api/v1/analytics/payment-summary",
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=30)
def get_failure_codes():
    response = requests.get(
        f"{API_URL}/api/v1/analytics/failure-codes",
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=30)
def get_payment_methods():
    response = requests.get(
        f"{API_URL}/api/v1/analytics/payment-methods",
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=30)
def get_incident_history():
    response = requests.get(
        f"{API_URL}/api/v1/reports/history",
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=30)
def get_incident_report(incident_id):
    response = requests.get(
        f"{API_URL}/api/v1/reports/{incident_id}",
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=30)
def get_incident_audit(incident_id):
    response = requests.get(
        f"{API_URL}/api/v1/reports/{incident_id}/audit",
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def update_incident_status(incident_id, new_status):
    response = requests.patch(
        f"{API_URL}/api/v1/reports/{incident_id}/status",
        json={"status": new_status},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def get_severity_badge(severity):
    severity_colors = {
        "CRITICAL": "🔴",
        "HIGH": "🟠",
        "MEDIUM": "🟡",
        "LOW": "🟢",
        "UNDETERMINED": "⚪",
    }

    icon = severity_colors.get(
        severity.upper(),
        "⚪",
    )

    return f"{icon} {severity.upper()}"

# --------------------------------------------------
# PAGE 1: OVERVIEW
# --------------------------------------------------

def show_overview():

    st.subheader("Payment Overview")

    summary = get_payment_summary()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Payments",
        f"{summary['total_payments']:,}",
    )

    col2.metric(
        "Successful Payments",
        f"{summary['successful_payments']:,}",
    )

    col3.metric(
        "Failed Payments",
        f"{summary['failed_payments']:,}",
    )

    col4.metric(
        "Success Rate",
        f"{summary['success_rate_percent']}%",
    )

    st.success("Connected to RazorPilot API and Neon database.")

    st.divider()

    st.subheader("Recent Incidents")

    incident_response = get_incident_history()
    incidents = incident_response.get("incidents", [])

    if incidents:
        incident_df = pd.DataFrame(incidents)

        st.metric("Total Incidents", len(incident_df))

        st.dataframe(
            incident_df.head(5),
            hide_index=True,
            width="stretch",
        )
    else:
        st.info("No incidents recorded yet.")


# --------------------------------------------------
# PAGE 2: PAYMENT ANALYTICS
# --------------------------------------------------

def show_payment_analytics():

    st.subheader("Payment Failure Analysis")

    failure_data = get_failure_codes()

    if failure_data:

        failure_df = pd.DataFrame(failure_data)

        failure_df = failure_df.rename(
            columns={
                "failure_code": "Failure Category",
                "occurrences": "Occurrences",
            }
        )

        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown("**Failure Categories**")

            st.bar_chart(
                failure_df.set_index("Failure Category")[
                    "Occurrences"
                ]
            )

        with col2:
            st.markdown("**Failure Breakdown**")

            st.dataframe(
                failure_df,
                hide_index=True,
                width="stretch",
            )

    else:
        st.info("No failure-code data available.")

    st.divider()

    st.subheader("Payment Method Analytics")

    method_data = get_payment_methods()

    if method_data:

        method_df = pd.DataFrame(method_data)

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Payment Volume by Method**")

            st.bar_chart(
                method_df.set_index("method")[
                    "total_payments"
                ]
            )

        with col2:
            st.markdown("**Failure Rate by Method (%)**")

            st.bar_chart(
                method_df.set_index("method")[
                    "failure_rate_percent"
                ]
            )

        st.markdown("**Detailed Payment Method Breakdown**")

        st.dataframe(
            method_df,
            hide_index=True,
            width="stretch",
        )

    else:
        st.info("No payment method data available.")


# --------------------------------------------------
# PAGE 3: INCIDENT MANAGEMENT
# --------------------------------------------------

def show_incident_management():

    st.subheader("🚨 Incident Management")

    incident_response = get_incident_history()
    incidents = incident_response.get("incidents", [])

    if not incidents:
        st.info("No incidents have been recorded yet.")
        return

    incident_df = pd.DataFrame(incidents)

    # Sort newest incidents first
    incident_df["created_at"] = pd.to_datetime(
        incident_df["created_at"]
    )

    incident_df = incident_df.sort_values(
        by="created_at",
        ascending=False,
    )

    # Format severity
    incident_df["severity"] = incident_df["severity"].apply(
        get_severity_badge
    )
    # Incident status summary
    open_count = (
        incident_df["incident_status"] == "OPEN"
    ).sum()

    investigating_count = (
        incident_df["incident_status"] == "INVESTIGATING"
    ).sum()

    resolved_count = (
        incident_df["incident_status"] == "RESOLVED"
    ).sum()

    st.markdown("### Incident Status Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("🟢 Open Incidents", int(open_count))
    col2.metric("🟡 Investigating", int(investigating_count))
    col3.metric("🔵 Resolved", int(resolved_count))

    st.divider()


    col1, col2 = st.columns(2)

    with col1:
        severity_filter = st.selectbox(
            "Filter by Severity",
            ["ALL"] + sorted(
                incident_df["severity"].dropna().unique().tolist()
            ),
        )

    with col2:
        status_filter = st.selectbox(
            "Filter by Status",
            ["ALL"] + sorted(
                incident_df["incident_status"].dropna().unique().tolist()
            ),
        )

    filtered_df = incident_df.copy()

    if severity_filter != "ALL":
        filtered_df = filtered_df[
            filtered_df["severity"] == severity_filter
        ]

    if status_filter != "ALL":
        filtered_df = filtered_df[
            filtered_df["incident_status"] == status_filter
        ]

    st.metric("Incidents Found", len(filtered_df))

    display_df = filtered_df.copy()

    display_df["severity"] = display_df["severity"].apply(
        get_severity_badge
    )

    st.dataframe(
        display_df,
        hide_index=True,
        width="stretch",
    )


# --------------------------------------------------
# PAGE 4: INCIDENT INVESTIGATION
# --------------------------------------------------

def show_incident_investigation():

    st.subheader("🔎 Incident Investigation")

    incident_response = get_incident_history()
    incidents = incident_response.get("incidents", [])

    if not incidents:
        st.info("Generate an incident report to begin an investigation.")
        return

    incident_options = {
        row["incident_id"]: row
        for row in incidents
    }

    selected_id = st.selectbox(
        "Select an incident",
        options=list(incident_options.keys()),
        format_func=lambda incident_id: (
            f"{incident_id} | "
            f"{incident_options[incident_id]['severity']} | "
            f"{incident_options[incident_id]['incident_status']}"
        ),
    )

    if st.button("Investigate Incident"):
        st.session_state["selected_incident_id"] = selected_id

    incident_id = st.session_state.get("selected_incident_id")

    if not incident_id:
        st.info("Select an incident and click Investigate Incident.")
        return

    if incident_id not in incident_options:
        st.warning("The selected incident is no longer in the history.")
        st.session_state.pop("selected_incident_id", None)
        return

    report = get_incident_report(incident_id)
    audit = get_incident_audit(incident_id)

    st.divider()

    st.markdown("### Incident Report")

    severity = report.get("severity", "UNDETERMINED")
    status = report.get("incident_status", "OPEN")

    st.markdown(
        f"**Severity:** {get_severity_badge(severity)}"
    )

    st.markdown(
        f"**Incident Status:** {status}"
    )

    st.info(
        report.get("summary", "No summary available.")
    )

    st.write(report.get("summary", "No summary available."))

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Severity",
        report.get("severity", "N/A"),
    )

    col2.metric(
        "Affected Merchants",
        report.get("impact", {}).get(
            "affected_merchants", "N/A"
        ),
    )

    col3.metric(
        "Root Cause",
        report.get("root_cause", {}).get(
            "status", "N/A"
        ),
    )
    st.markdown("### Investigation Findings")

    findings = report.get("findings", [])

    if findings:
        for finding in findings:
            st.write(f"• {finding}")
    else:
        st.info("No investigation findings available.")

    st.divider()

    st.markdown("### Recommended Actions")

    recommendations = report.get("recommendations", [])

    if recommendations:
        for recommendation in recommendations:
            st.write(f"👉 {recommendation}")
    else:
        st.info("No recommendations available.")
    with st.expander("Full Investigation Report"):
        st.json(report)

    with st.expander("Incident Audit History"):
        st.json(audit)

    st.divider()

    st.markdown("### Update Incident Status")

    current_status = report.get("incident_status", "OPEN")

    status_options = [
        "OPEN",
        "INVESTIGATING",
        "RESOLVED",
    ]

    if current_status not in status_options:
        current_status = "OPEN"

    new_status = st.selectbox(
        "New Status",
        status_options,
        index=status_options.index(current_status),
    )

    if st.button("Update Incident Status"):

        try:
            result = update_incident_status(
                incident_id,
                new_status,
            )

            st.success(result["message"])

            get_incident_history.clear()
            get_incident_report.clear()
            get_incident_audit.clear()

            st.rerun()

        except requests.exceptions.RequestException as error:
            st.error(f"Status update failed: {error}")


# --------------------------------------------------
# PAGE ROUTING
# --------------------------------------------------

try:

    if page == "Overview":
        show_overview()

    elif page == "Payment Analytics":
        show_payment_analytics()

    elif page == "Incident Management":
        show_incident_management()

    elif page == "Incident Investigation":
        show_incident_investigation()
    elif page == "AI Assistant":
        st.title("🤖 RazorPilot AI Assistant")
        st.caption("AI-powered payment operations investigation")

        st.divider()

        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        # Display previous messages
        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Chat input
        question = st.chat_input(
            "Ask RazorPilot about payment failures..."
        )

        if question:
            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):
                with st.spinner("RazorPilot is investigating..."):
                    try:
                        response = requests.post(
                            f"{API_URL}/api/v1/agent/chat",
                            json={"question": question},
                            timeout=120,
                        )

                        response.raise_for_status()
                        answer = response.json()["answer"]

                        try:
                            report = json.loads(answer)
                            st.markdown(report.get("ai_interpretation", answer))
                        except (json.JSONDecodeError, TypeError):
                            st.markdown(answer)

                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": answer
                        })

                    except requests.RequestException as e:
                        st.error(f"Unable to contact RazorPilot API: {e}")

except requests.exceptions.RequestException as error:

    st.error(
        "Unable to connect to RazorPilot API. "
        "Make sure FastAPI is running."
    )

    st.caption(str(error))

except (KeyError, ValueError) as error:

    st.error("Unexpected API response.")

    st.caption(str(error))
