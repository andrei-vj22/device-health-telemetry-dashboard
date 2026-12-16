
import os
from datetime import datetime

import streamlit as st

from netconf.connection import get_device_telemetry
from dashboard.interface import show_dashboard
from alerts.webex import send_webex_alert
from monitoring.thresholds import check_thresholds


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Device Health Dashboard",
    page_icon="🖥️",
    layout="wide"
)


# ==========================================
# SESSION STATE
# ==========================================

if "telemetry" not in st.session_state:
    st.session_state.telemetry = None

if "alerts" not in st.session_state:
    st.session_state.alerts = []

if "last_webex_alert_signature" not in st.session_state:
    st.session_state.last_webex_alert_signature = None

if "auto_monitoring" not in st.session_state:
    st.session_state.auto_monitoring = True

if "manual_refresh_requested" not in st.session_state:
    st.session_state.manual_refresh_requested = False

if "last_successful_retrieval" not in st.session_state:
    st.session_state.last_successful_retrieval = None

if "retrieval_error" not in st.session_state:
    st.session_state.retrieval_error = None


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
# SIDEBAR - CONNECTION SETTINGS
# ==========================================

st.sidebar.title("Device Connection")

st.sidebar.success("NETCONF Device Monitoring")

st.sidebar.write("**Device:** Cisco Catalyst 9000")
st.sidebar.write("**Protocol:** NETCONF")
st.sidebar.write("**Port:** 830")

st.sidebar.divider()

st.sidebar.checkbox(
    "Enable automatic monitoring (5 minutes refresh)",
    key="auto_monitoring"
)

if st.sidebar.button(
    "🔄 Retrieve Device Telemetry",
    type="primary",
    use_container_width=True
):
    st.session_state.manual_refresh_requested = True


# ==========================================
# AUTOMATIC TELEMETRY MONITORING
# ==========================================

@st.fragment(
    run_every=(
        "300s"
        if st.session_state.auto_monitoring
        else None
    )
)
def monitoring_dashboard():

    auto_enabled = st.session_state.auto_monitoring
    manual_requested = st.session_state.manual_refresh_requested

    # --------------------------------------
    # RETRIEVE TELEMETRY
    # --------------------------------------

    if auto_enabled or manual_requested:

        st.session_state.manual_refresh_requested = False

        try:

            username, password = get_credentials()
            st.sidebar.write("Username:", username)
            st.sidebar.write("Password loaded:", bool(password))

            if not password:
                raise ValueError(
                    "NETCONF password is missing. "
                    "Check your .streamlit/secrets.toml file."
                )

            with st.spinner(
                "Connecting to Cisco device and retrieving telemetry..."
            ):

                telemetry = get_device_telemetry(
                    username=username,
                    password=password
                )

            st.session_state.telemetry = telemetry
            st.session_state.retrieval_error = None

            st.session_state.last_successful_retrieval = (
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )

        except Exception as error:

            st.session_state.retrieval_error = str(error)

    # --------------------------------------
    # RETRIEVAL STATUS
    # --------------------------------------

    if st.session_state.retrieval_error:

        st.error(
            "Unable to retrieve device telemetry: "
            f"{st.session_state.retrieval_error}"
        )

    if st.session_state.last_successful_retrieval:

        st.caption(
            "Last successful retrieval: "
            f"{st.session_state.last_successful_retrieval}"
        )

    if auto_enabled:

        st.caption(
            "Automatic monitoring is enabled. "
            "Telemetry refreshes every 5 minutes."
        )

    else:

        st.caption(
            "Automatic monitoring is disabled. "
            "Use the manual retrieval button to update telemetry."
        )

    # --------------------------------------
    # MAIN DASHBOARD
    # --------------------------------------

    telemetry = st.session_state.telemetry

    if telemetry is None:

        st.title("Device Health & Telemetry Dashboard")

        st.write(
            "Connect to your Cisco network device to retrieve "
            "NETCONF telemetry and monitor device health."
        )

        st.info(
            "The dashboard is waiting for a NETCONF connection. "
            "Enable automatic monitoring or use the manual "
            "retrieval button."
        )

        return

    # Display Lorenz's dashboard using Enzo's telemetry.
    show_dashboard(telemetry)

    st.divider()

    # ======================================
    # THRESHOLD MONITORING - LLOYD
    # ======================================

    st.subheader("🚨 Threshold Monitoring")

    cpu = telemetry.get("cpu_usage")
    memory = telemetry.get("memory_usage")

    try:

        alerts = check_thresholds(telemetry) or []

        st.session_state.alerts = alerts

        monitored_metrics = [
            metric
            for metric in ["cpu_usage", "memory_usage"]
            if telemetry.get(metric) is not None
        ]

        if alerts:

            for alert in alerts:

                alert = str(alert)

                if alert.startswith("[CRITICAL]"):
                    st.error(alert)

                elif alert.startswith("[WARNING]"):
                    st.warning(alert)

                else:
                    st.info(alert)

        elif monitored_metrics:

            st.success(
                "All available device health metrics "
                "are within configured thresholds."
            )

        else:

            st.info(
                "CPU and memory telemetry are unavailable. "
                "Threshold monitoring cannot be completed."
            )

    except Exception as error:

        st.warning(
            f"Threshold monitoring is unavailable: {error}"
        )

        st.session_state.alerts = []

    # ======================================
    # AUTOMATIC WEBEX NOTIFICATIONS - LLOYD
    # ======================================

    st.divider()

    st.subheader("📨 Automatic Webex Notifications")

    if st.session_state.alerts:

        current_alerts = tuple(
            str(alert)
            for alert in st.session_state.alerts
        )

        # Send only when the active alert set changes.
        if current_alerts != st.session_state.last_webex_alert_signature:

            try:

                message = (
                    "**🚨 DEVICE HEALTH ALERT**\n\n"
                    f"**Device:** {telemetry.get('device_name', 'Unknown')}\n"
                    f"**IP Address:** {telemetry.get('device_ip', 'N/A')}\n"
                    f"**CPU Usage:** {cpu if cpu is not None else 'N/A'}%\n"
                    f"**Memory Usage:** {memory if memory is not None else 'N/A'}%\n\n"
                    "**Detected Issues:**\n"
                    + "\n".join(
                        f"- {alert}"
                        for alert in current_alerts
                    )
                )

                send_webex_alert(message)

                st.session_state.last_webex_alert_signature = (
                    current_alerts
                )

                st.success(
                    "Threshold alerts automatically sent to Webex!"
                )

            except Exception as error:

                st.error(
                    f"Unable to send Webex notification: {error}"
                )

        else:

            st.info(
                "These active alerts have already been sent to Webex."
            )

    else:

        st.session_state.last_webex_alert_signature = None

        st.success(
            "No active threshold alerts. No Webex notification needed."
        )

    # ======================================
    # RAW NETCONF DATA
    # ======================================

    st.divider()

    st.subheader("Raw NETCONF Data")

    with st.expander("View Retrieved Device Telemetry"):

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


# ==========================================
# RUN DASHBOARD
# ==========================================

monitoring_dashboard()


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Device Health & Telemetry Alerting Dashboard | "
    "Python | NETCONF | Cisco IOS XE | Streamlit | "
    "Webex API | Jenkins"
)
