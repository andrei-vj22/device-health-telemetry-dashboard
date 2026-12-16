
import streamlit as st
from datetime import datetime

from monitoring.thresholds import check_thresholds
from alerts.webex import send_webex_alert


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Automatic Monitoring Test",
    page_icon="🧪",
    layout="wide"
)

st.title("🧪 Automatic Device Monitoring Test")

st.write(
    "Test automatic telemetry updates, threshold monitoring, "
    "and Webex notifications using simulated device data."
)


# ==========================================
# SESSION STATE
# ==========================================

if "test_cpu" not in st.session_state:
    st.session_state.test_cpu = 95

if "test_memory" not in st.session_state:
    st.session_state.test_memory = 98

if "last_alert_signature" not in st.session_state:
    st.session_state.last_alert_signature = None

if "test_auto_monitoring" not in st.session_state:
    st.session_state.test_auto_monitoring = True


# ==========================================
# TEST CONTROLS
# ==========================================

st.sidebar.title("Test Controls")

st.sidebar.checkbox(
    "Enable automatic monitoring",
    key="test_auto_monitoring"
)

st.sidebar.slider(
    "CPU Usage (%)",
    min_value=0,
    max_value=100,
    key="test_cpu"
)

st.sidebar.slider(
    "Memory Usage (%)",
    min_value=0,
    max_value=100,
    key="test_memory"
)

st.sidebar.write("Refresh interval: 30 seconds")


# ==========================================
# AUTOMATIC MONITORING
# ==========================================

@st.fragment(
    run_every=(
        "30s"
        if st.session_state.test_auto_monitoring
        else None
    )
)
def run_test_monitoring():

    # Simulated telemetry
    telemetry = {
        "device_name": "Cisco Catalyst 9000 - TEST",
        "device_ip": "192.168.1.100",
        "connection_status": "Connected",
        "cpu_usage": st.session_state.test_cpu,
        "memory_usage": st.session_state.test_memory,
        "interface_status": "UP"
    }

    # Display metrics
    st.subheader("Simulated Device Telemetry")

    col1, col2 = st.columns(2)

    col1.metric(
        "CPU Usage",
        f"{telemetry['cpu_usage']}%"
    )

    col2.metric(
        "Memory Usage",
        f"{telemetry['memory_usage']}%"
    )

    st.caption(
        f"Last checked: {datetime.now().strftime('%H:%M:%S')}"
    )

    st.divider()

    # ======================================
    # THRESHOLD MONITORING
    # ======================================

    st.subheader("🚨 Threshold Monitoring")

    alerts = check_thresholds(telemetry) or []

    if alerts:

        for alert in alerts:

            alert = str(alert)

            if alert.startswith("[CRITICAL]"):
                st.error(alert)

            elif alert.startswith("[WARNING]"):
                st.warning(alert)

            else:
                st.info(alert)

    else:

        st.success("No threshold alerts detected.")

    # ======================================
    # WEBEX NOTIFICATIONS
    # ======================================

    st.divider()

    st.subheader("📨 Automatic Webex Notifications")

    if alerts:

        current_signature = tuple(
            str(alert) for alert in alerts
        )

        if current_signature != st.session_state.last_alert_signature:

            try:

                message = (
                    "**🚨 MANUAL TEST DEVICE HEALTH ALERT**\n\n"
                    f"**Device:** {telemetry['device_name']}\n"
                    f"**CPU Usage:** {telemetry['cpu_usage']}%\n"
                    f"**Memory Usage:** {telemetry['memory_usage']}%\n\n"
                    "**Detected Issues:**\n"
                    + "\n".join(
                        f"- {alert}" for alert in alerts
                    )
                )

                send_webex_alert(message)

                st.session_state.last_alert_signature = (
                    current_signature
                )

                st.success(
                    "Webex notification sent automatically!"
                )

            except Exception as error:

                st.error(
                    f"Webex notification failed: {error}"
                )

        else:

            st.info(
                "This alert has already been sent to Webex."
            )

    else:

        st.session_state.last_alert_signature = None

        st.success(
            "No Webex notification needed."
        )


# ==========================================
# RUN MONITORING
# ==========================================

run_test_monitoring()
