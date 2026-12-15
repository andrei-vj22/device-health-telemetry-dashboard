
import os
import streamlit as st

from netconf.connection import get_device_telemetry
from dashboard.interface import show_dashboard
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

if st.sidebar.button(
    "🔄 Retrieve Device Telemetry",
    type="primary",
    use_container_width=True
):

    try:
        username, password = get_credentials()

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
        st.session_state.alerts = []

        st.sidebar.success("Telemetry retrieved successfully!")

    except Exception as error:

        st.session_state.telemetry = None
        st.session_state.alerts = []

        st.error(
            f"Unable to retrieve device telemetry: {error}"
        )


# ==========================================
# MAIN DASHBOARD
# ==========================================

telemetry = st.session_state.telemetry

if telemetry is not None:

    # Display Lorenz's dashboard using Enzo's live data.
    show_dashboard(telemetry)

    st.divider()

    # ======================================
    # THRESHOLD MONITORING - LLOYD
    # ======================================

    st.subheader("🚨 Threshold Monitoring")

    # Evaluate available telemetry independently.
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

    # ======================================
    # WEBEX NOTIFICATIONS - LLOYD
    # ======================================

    st.divider()

    st.subheader("📨 Webex Notifications")

    if st.session_state.alerts:

        st.warning(
            "One or more device health alerts were detected."
        )

        if st.button("Send Alerts to Webex"):

            try:

                from alerts.webex import send_webex_alert

                message = "\n".join(
                    str(alert)
                    for alert in st.session_state.alerts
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

else:

    st.title("Device Health & Telemetry Dashboard")

    st.write(
        "Connect to your Cisco network device to retrieve "
        "live NETCONF telemetry and monitor device health."
    )

    st.info(
        "The dashboard is waiting for a NETCONF connection. "
        "Use the button in the sidebar to retrieve device telemetry."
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


