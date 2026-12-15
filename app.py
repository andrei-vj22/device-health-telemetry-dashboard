
import streamlit as st

# ==========================================
# DEVICE HEALTH & TELEMETRY ALERTING DASHBOARD
# Main application
# ==========================================

st.set_page_config(
    page_title="Device Health Dashboard",
    page_icon="🖥️",
    layout="wide"
)

# Import Lorenz's dashboard
from dashboard.interface import show_dashboard


# ==========================================
# SAMPLE TELEMETRY
# ==========================================

sample_data = {
    "device_name": "Cisco Router (Sample)",
    "device_type": "Router",
    "ip_address": "192.168.1.1",
    "location": "Network Core",
    "cpu_usage": 45,
    "memory_usage": 62,
    "interface_status": "UP"
}


# ==========================================
# SESSION STATE
# ==========================================

if "telemetry" not in st.session_state:
    st.session_state.telemetry = None

if "alerts" not in st.session_state:
    st.session_state.alerts = []


# ==========================================
# SIDEBAR - TELEMETRY SOURCE
# ==========================================

st.sidebar.subheader("Connection Settings")

data_source = st.sidebar.selectbox(
    "Telemetry Source",
    [
        "Sample Data (Development)",
        "Live NETCONF Device"
    ]
)

st.sidebar.info(
    "Choose Sample Data for development or "
    "Live NETCONF Device to retrieve actual telemetry."
)


# ==========================================
# TELEMETRY RETRIEVAL
# ==========================================

telemetry = None

if data_source == "Sample Data (Development)":

    telemetry = sample_data

    st.session_state.telemetry = sample_data

    st.warning(
        "DEVELOPMENT MODE: Displaying simulated telemetry. "
        "These values are not from a real network device."
    )

else:

    st.subheader("Live Device Connection")

    if st.button("Retrieve Device Telemetry"):

        try:
            from netconf.telemetry import get_device_telemetry

            with st.spinner("Connecting to network device..."):

                live_data = get_device_telemetry()

            st.session_state.telemetry = live_data

            st.success("Telemetry retrieved successfully!")

        except Exception as error:

            st.session_state.telemetry = None

            st.error(
                f"Unable to retrieve telemetry: {error}"
            )

    telemetry = st.session_state.telemetry

    if telemetry is None:

        st.info(
            "Click 'Retrieve Device Telemetry' "
            "to connect to your Cisco device."
        )


# ==========================================
# DISPLAY LORENZ'S DASHBOARD
# ==========================================

if telemetry is not None:

    show_dashboard(telemetry)


    # ======================================
    # THRESHOLD MONITORING - LLOYD
    # ======================================

    st.divider()

    st.subheader("🚨 Threshold Monitoring")

    alerts = []

    try:

        from monitoring.thresholds import check_thresholds

        alerts = check_thresholds(telemetry)

        st.session_state.alerts = alerts

        if alerts:

            for alert in alerts:
                st.warning(str(alert))

        else:

            st.success(
                "All monitored metrics are within configured thresholds."
            )

    except Exception as error:

        st.session_state.alerts = []

        st.info(
            "Threshold monitoring module is not yet available. "
            "This will be connected to Lloyd's implementation."
        )

        st.caption(f"Details: {error}")


    # ======================================
    # WEBEX NOTIFICATIONS - LLOYD
    # ======================================

    st.divider()

    st.subheader("📨 Webex Notifications")

    if alerts:

        st.warning(
            "One or more threshold alerts were detected."
        )

        if st.button("Send Alerts to Webex"):

            try:

                from alerts.webex import send_webex_alert

                message = "\n".join(
                    str(alert) for alert in alerts
                )

                send_webex_alert(message)

                st.success(
                    "Alert sent to Webex successfully!"
                )

            except Exception as error:

                st.error(
                    f"Unable to send Webex alert: {error}"
                )

    else:

        st.info(
            "No alerts to send. All monitored metrics are currently normal."
        )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Device Health & Telemetry Alerting Dashboard | "
    "Python | NETCONF | Streamlit | Webex API | Jenkins"
)
