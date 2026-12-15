
import os
import streamlit as st
import pandas as pd

from netconf.connection import get_device_telemetry


# ==========================================
# DEVICE HEALTH & TELEMETRY DASHBOARD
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
    "Monitor Cisco network device health, retrieve live "
    "NETCONF telemetry, and receive alerts when thresholds "
    "are exceeded."
)

st.divider()


# ==========================================
# SESSION STATE
# ==========================================

if "telemetry" not in st.session_state:
    st.session_state.telemetry = None

if "alerts" not in st.session_state:
    st.session_state.alerts = []


# ==========================================
# CREDENTIALS
# ==========================================

def get_credentials():

    username = os.getenv("NETCONF_USERNAME", "beltrane")
    password = os.getenv("NETCONF_PASSWORD")

    try:
        username = st.secrets.get(
            "NETCONF_USERNAME", username
        )

        password = st.secrets.get(
            "NETCONF_PASSWORD", password
        )

    except Exception:
        pass

    return username, password


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("Dashboard Settings")

st.sidebar.success("Live NETCONF Device")

st.sidebar.write(
    "**Device:** Cisco Catalyst 9000"
)

st.sidebar.write(
    "**Connection:** NETCONF"
)

st.sidebar.write(
    "**Port:** 830"
)

st.sidebar.divider()

if st.sidebar.button(
    "🔄 Refresh Device Telemetry",
    use_container_width=True
):

    st.session_state.telemetry = None
    st.session_state.alerts = []
    st.rerun()


# ==========================================
# LIVE DEVICE CONNECTION
# ==========================================

st.subheader("Live Device Connection")

if st.button(
    "Retrieve Device Telemetry",
    type="primary"
):

    try:

        username, password = get_credentials()

        with st.spinner(
            "Connecting to Cisco Catalyst 9000 and retrieving NETCONF data..."
        ):

            telemetry = get_device_telemetry(
                username=username,
                password=password
            )

        st.session_state.telemetry = telemetry

        st.session_state.alerts = []

        st.success(
            "NETCONF telemetry retrieved successfully!"
        )

    except Exception as error:

        st.session_state.telemetry = None
        st.session_state.alerts = []

        st.error(
            f"Unable to retrieve device telemetry: {error}"
        )


# ==========================================
# DISPLAY TELEMETRY
# ==========================================

telemetry = st.session_state.telemetry


if telemetry is not None:

    st.divider()

    # ======================================
    # DEVICE INFORMATION
    # ======================================

    st.subheader("Device Information")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Device Hostname",
            telemetry.get("device_name", "N/A")
        )

    with col2:

        st.metric(
            "Connection Status",
            telemetry.get("connection_status", "Unknown")
        )

    with col3:

        st.metric(
            "Device Address",
            telemetry.get("device_ip", "N/A")
        )

    st.divider()

    # ======================================
    # DEVICE HEALTH METRICS
    # ======================================

    st.subheader("Device Health Metrics")

    cpu = telemetry.get("cpu_usage")
    memory = telemetry.get("memory_usage")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            label="CPU Utilization",
            value=f"{cpu}%" if cpu is not None else "N/A"
        )

    with col2:

        st.metric(
            label="Memory Utilization",
            value=f"{memory}%" if memory is not None else "N/A"
        )

    with col3:

        st.metric(
            label="Interface Status",
            value=telemetry.get("interface_status", "UNKNOWN")
        )

    st.caption(
        "CPU and memory values are displayed only when "
        "the corresponding NETCONF operational data is available."
    )

    st.divider()

    # ======================================
    # INTERFACE STATISTICS
    # ======================================

    st.subheader("Interface Statistics")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Total Interfaces",
            telemetry.get("total_interfaces", 0)
        )

    with col2:

        st.metric(
            "Interfaces UP",
            telemetry.get("interfaces_up", 0)
        )

    with col3:

        st.metric(
            "Interfaces DOWN",
            telemetry.get("interfaces_down", 0)
        )

    # ======================================
    # INTERFACE TABLE
    # ======================================

    st.subheader("Network Interfaces")

    interfaces = telemetry.get("interfaces", [])

    if interfaces:

        interface_df = pd.DataFrame(interfaces)

        interface_df = interface_df.rename(
            columns={
                "name": "Interface",
                "admin_status": "Administrative Status",
                "oper_status": "Operational Status",
                "speed": "Speed"
            }
        )

        st.dataframe(
            interface_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.warning(
            "No interface operational data was returned "
            "by the NETCONF server."
        )

    st.divider()

    # ======================================
    # THRESHOLD MONITORING
    # ======================================

    st.subheader("Threshold Monitoring")

    alerts = []

    if cpu is not None and memory is not None:

        try:

            from monitoring.thresholds import check_thresholds

            alerts = check_thresholds(telemetry) or []

        except Exception as error:

            st.warning(
                f"Threshold monitoring unavailable: {error}"
            )

    else:

        st.info(
            "CPU or memory telemetry is unavailable. "
            "Threshold checks requiring these metrics were skipped."
        )

    st.session_state.alerts = alerts

    if alerts:

        for alert in alerts:
            st.warning(str(alert))

    elif cpu is not None and memory is not None:

        st.success(
            "All monitored metrics are within configured thresholds."
        )

    # ======================================
    # WEBEX NOTIFICATIONS
    # ======================================

    st.divider()

    st.subheader("Webex Notifications")

    if alerts:

        st.warning(
            "One or more device health alerts were detected."
        )

        if st.button("Send Alerts to Webex"):

            try:

                from alerts.webex import send_webex_alert

                message = "\n".join(
                    str(alert) for alert in alerts
                )

                send_webex_alert(message)

                st.success(
                    "Alerts sent to Webex successfully!"
                )

            except Exception as error:

                st.error(
                    f"Unable to send Webex alert: {error}"
                )

    else:

        st.info("No alerts to send.")

    # ======================================
    # RAW TELEMETRY DATA
    # ======================================

    st.divider()

    st.subheader("Raw NETCONF Data")

    with st.expander("View Retrieved Device Telemetry"):

        # Avoid displaying the entire running configuration
        # in the telemetry summary.
        display_data = {
            key: value
            for key, value in telemetry.items()
            if key != "running_configuration"
        }

        st.json(display_data)

    with st.expander("View Running Configuration"):

        configuration = telemetry.get(
            "running_configuration"
        )

        if configuration:
            st.code(configuration, language="xml")
        else:
            st.info("Running configuration is unavailable.")


else:

    st.info(
        "The dashboard is waiting for a NETCONF connection. "
        "Click 'Retrieve Device Telemetry' to load actual device data."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Device Health & Telemetry Alerting Dashboard | "
    "Python | NETCONF | Cisco IOS XE | Streamlit | "
    "Webex API | Jenkins"
)
