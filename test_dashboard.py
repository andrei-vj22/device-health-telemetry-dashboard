
import streamlit as st
from dashboard.interface import show_dashboard

# Simulated telemetry for dashboard testing
sample_data = {
    "device_name": "Cisco IOS XE Router (Sample)",
    "cpu_usage": 45,
    "memory_usage": 62,
    "interface_status": "UP"
}

st.set_page_config(
    page_title="Network Device Dashboard",
    layout="wide"
)

show_dashboard(sample_data)
