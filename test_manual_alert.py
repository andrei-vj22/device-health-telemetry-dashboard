
import streamlit as st
from monitoring.thresholds import check_thresholds
from alerts.webex import send_webex_alert

st.title("Manual Device Health Alert Test")

st.write("Simulate high CPU and memory usage to test Webex notifications.")

# Simulated device telemetry
test_telemetry = {
    "device_name": "Cisco Catalyst 9000 - TEST",
    "device_ip": "192.168.1.100",
    "cpu_usage": 95,
    "memory_usage": 98,
    "interface_status": "UP"
}

st.subheader("Simulated Telemetry")

st.metric("CPU Usage", f"{test_telemetry['cpu_usage']}%")
st.metric("Memory Usage", f"{test_telemetry['memory_usage']}%")

# Run actual threshold function
alerts = check_thresholds(test_telemetry) or []

st.subheader("Threshold Results")

if alerts:
    for alert in alerts:
        st.error(str(alert))
else:
    st.warning("No alerts detected. Check your threshold settings.")

# Send alerts manually
if st.button("Send Test Alerts to Webex"):
    if not alerts:
        st.warning("No threshold alerts to send.")
    else:
        message = (
            "**🚨 MANUAL DEVICE HEALTH TEST**\n\n"
            f"**Device:** {test_telemetry['device_name']}\n"
            f"**CPU:** {test_telemetry['cpu_usage']}%\n"
            f"**Memory:** {test_telemetry['memory_usage']}%\n\n"
            + "\n".join(f"- {alert}" for alert in alerts)
        )

        try:
            send_webex_alert(message)
            st.success("Test alert successfully sent to Webex!")
        except Exception as error:
            st.error(f"Webex notification failed: {error}")
