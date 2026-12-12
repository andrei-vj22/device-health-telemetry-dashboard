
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

# ==========================================
# APPLICATION HEADER
# ==========================================

st.title("Device Health & Telemetry Dashboard")

st.write(
    "Monitor network device health, retrieve telemetry, "
    "and receive alerts when configured thresholds are exceeded."
)

st.divider()

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("Dashboard Settings")

data_source = st.sidebar.selectbox(
    "Telemetry Source",
    ["Sample Data (Development)", "Live NETCONF Device"]
)

st.sidebar.info(
    "Sample data is for dashboard development only. "
    "Use Live NETCONF Device to retrieve actual device telemetry."
)

# ==========================================
# SAMPLE TELEMETRY
# ==========================================

sample_data = {
    "device_name": "Cisco Network Device (Sample)",
    "cpu_usage": 45,
    "memory_usage": 62,
    "interface_status": "UP"
}

# ==========================================
# TELEMETRY RETRIEVAL
# ==========================================

if "telemetry" not in st.session_state:
    st.session_state.telemetry = None

if data_source == "Sample Data (Development)":

    telemetry = sample_data

    st.warning(
        "Development mode: The displayed values are simulated, "
        "not retrieved from a real network device."
    )

else:

    st.subheader("Live Device Connection")

    if st.button("Retrieve Device Telemetry"):

        try:
            from netconf.telemetry import get_device_telemetry

            with st.spinner("Connecting to network device..."):
                telemetry = get_device_telemetry()

            st.session_state.telemetry = telemetry
            st.success("Telemetry retrieved successfully!")

        except Exception as error:
            st.session_state.telemetry = None
            st.error(f"Unable to retrieve telemetry: {error}")

    telemetry = st.session_state.telemetry

    if telemetry is None:
        st.info("Click the button above to retrieve live telemetry.")

# ==========================================
# DISPLAY TELEMETRY
# ==========================================

if telemetry is not None:

    st.subheader("Device Information")

    st.write(f"**Device:** {telemetry['device_name']}")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="CPU Utilization",
            value=f"{telemetry['cpu_usage']}%"
        )

    with col2:
        st.metric(
            label="Memory Utilization",
            value=f"{telemetry['memory_usage']}%"
        )

    with col3:
        st.metric(
            label="Interface Status",
            value=telemetry["interface_status"]
        )

    st.divider()

    # ======================================
    # THRESHOLD MONITORING
    # ======================================

    st.subheader("Threshold Monitoring")

    try:
        from monitoring.thresholds import check_thresholds

        alerts = check_thresholds(telemetry)

        if alerts:
            for alert in alerts:
                st.warning(alert)
        else:
            st.success("All monitored metrics are within configured thresholds.")

    except Exception as error:
        alerts = []
        st.info(
            "Threshold monitoring module is not yet available. "
            "This will be connected to Lloyd's implementation."
        )

    # ======================================
    # WEBEX ALERTS
    # ======================================

    st.subheader("Webex Notifications")

    if alerts:

        st.warning("One or more threshold alerts were detected.")

        if st.button("Send Alerts to Webex"):

            try:
                from alerts.webex import send_webex_alert

                message = "\n".join(str(alert) for alert in alerts)

                send_webex_alert(message)

                st.success("Alert sent to Webex successfully!")

            except Exception as error:
                st.error(f"Unable to send Webex alert: {error}")

    else:
        st.info("No alerts to send.")

    # ======================================
    # RAW TELEMETRY DATA
    # ======================================

    with st.expander("View Raw Telemetry Data"):
        st.json(telemetry)

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Device Health & Telemetry Alerting Dashboard | "
    "Developed using Python, NETCONF, Streamlit, Webex API, and Jenkins."
)
