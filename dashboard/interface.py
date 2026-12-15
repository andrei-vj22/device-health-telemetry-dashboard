
import streamlit as st
import pandas as pd


# =====================================================
# PAGE STYLING
# =====================================================

def apply_dashboard_style():
    st.markdown("""
        <style>
        .stApp {
            background-color: #080D19;
            color: #E5E7EB;
        }

        [data-testid="stSidebar"] {
            background-color: #0D1424;
            border-right: 1px solid #202B40;
        }

        [data-testid="stHeader"] {
            background-color: transparent;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        .dashboard-title {
            font-size: 30px;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 3px;
        }

        .dashboard-subtitle {
            color: #94A3B8;
            font-size: 14px;
            margin-bottom: 25px;
        }

        .metric-card {
            background-color: #151E30;
            border: 1px solid #263248;
            border-radius: 12px;
            padding: 20px;
            min-height: 110px;
        }

        .metric-label {
            color: #A0AEC0;
            font-size: 13px;
        }

        .metric-value {
            font-size: 30px;
            font-weight: 700;
            margin-top: 8px;
        }

        .section-title {
            color: #F1F5F9;
            font-size: 19px;
            font-weight: 600;
            margin-top: 15px;
            margin-bottom: 5px;
        }

        .status-online {
            color: #34D399;
            font-weight: 600;
        }

        .status-warning {
            color: #FBBF24;
            font-weight: 600;
        }

        .status-offline {
            color: #F87171;
            font-weight: 600;
        }

        div[data-testid="stDataFrame"] {
            border: 1px solid #263248;
            border-radius: 10px;
        }

        div[data-testid="stMetric"] {
            background-color: #151E30;
            border: 1px solid #263248;
            padding: 15px;
            border-radius: 10px;
        }

        div[data-testid="stMetricLabel"] {
            color: #A0AEC0;
        }

        div[data-testid="stMetricValue"] {
            color: #F8FAFC;
        }

        </style>
    """, unsafe_allow_html=True)


# =====================================================
# SAMPLE DATA FOR DEVELOPMENT
# =====================================================

def get_demo_devices():

    return [
        {
            "device_name": "Router-Main",
            "device_type": "Router",
            "ip_address": "192.168.1.1",
            "status": "Online",
            "cpu_usage": 45,
            "memory_usage": 52,
            "location": "Network Core"
        },
        {
            "device_name": "Switch-05",
            "device_type": "Switch",
            "ip_address": "192.168.1.50",
            "status": "Warning",
            "cpu_usage": 88,
            "memory_usage": 92,
            "location": "Floor 3"
        },
        {
            "device_name": "Router-Backup",
            "device_type": "Router",
            "ip_address": "192.168.1.2",
            "status": "Online",
            "cpu_usage": 32,
            "memory_usage": 45,
            "location": "Network Core"
        },
        {
            "device_name": "Switch-08",
            "device_type": "Switch",
            "ip_address": "192.168.1.51",
            "status": "Offline",
            "cpu_usage": None,
            "memory_usage": None,
            "location": "Floor 5"
        }
    ]


# =====================================================
# NORMALIZE TELEMETRY DATA
# =====================================================

def normalize_devices(data):

    if isinstance(data, list):
        devices = data

    elif isinstance(data, dict) and isinstance(data.get("devices"), list):
        devices = data["devices"]

    elif isinstance(data, dict) and data:
        # Supports Enzo's single-device NETCONF dictionary.
        devices = [data]

    else:
        return get_demo_devices(), True

    normalized = []

    for device in devices:

        if not isinstance(device, dict):
            continue

        cpu = device.get("cpu_usage")
        memory = device.get("memory_usage")

        interface_status = str(
            device.get("interface_status", "")
        ).upper()

        # Determine device health.
        if interface_status == "DOWN":
            status = "Offline"

        elif (
            (cpu is not None and float(cpu) >= 80)
            or (memory is not None and float(memory) >= 85)
        ):
            status = "Warning"

        elif interface_status == "UP":
                            status = "Online"
        
        elif interface_status == "PARTIAL":
                            status = "Warning"
        
        elif interface_status == "UNKNOWN":
                            status = "Unknown"
        
        else:
                            status = str(
                                device.get("status", "Unknown")
                            ).title()
        
        normalized.append({
            "Device": device.get(
                "device_name",
                device.get("name", "Unknown Device")
            ),
            "Type": device.get("device_type", "Network Device"),
           "IP Address": device.get(
    "device_ip",
    device.get("ip_address", "N/A")
),
            "Status": status,
            "CPU": cpu,
            "Memory": memory,
            "Location": device.get("location", "N/A")
        })

    if not normalized:
        return get_demo_devices(), True

    return normalized, False


# =====================================================
# MAIN DASHBOARD
# =====================================================

def show_dashboard(data):

    apply_dashboard_style()

    devices, is_demo = normalize_devices(data)

    # Convert to DataFrame
    df = pd.DataFrame(devices)

    # =================================================
    # SIDEBAR
    # =================================================

    with st.sidebar:

        st.markdown("""
            <h2 style="color:#F8FAFC;">
                🌐 NetMonitor
            </h2>
            <p style="color:#94A3B8;font-size:12px;">
                Network Monitoring Platform
            </p>
        """, unsafe_allow_html=True)

        st.divider()

        page = st.radio(
            "Navigation",
            [
                "Dashboard",
                "Devices",
                "Analytics",
                "Settings"
            ],
            label_visibility="collapsed"
        )

        st.divider()

        st.markdown(
            "<p style='color:#64748B;font-size:12px;'>"
            "Device Health & Telemetry System"
            "</p>",
            unsafe_allow_html=True
        )

    # =================================================
    # HEADER
    # =================================================

    st.markdown(
        '<div class="dashboard-title">NetMonitor</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="dashboard-subtitle">'
        'Monitor device health, network status, and telemetry.'
        '</div>',
        unsafe_allow_html=True
    )

    if is_demo:
        st.info(
            "DEMO MODE: Displaying simulated device data. "
            "No live network-device connection is being used."
        )

    # =================================================
    # DASHBOARD PAGE
    # =================================================

    if page == "Dashboard":

        total_devices = len(df)

        online = len(df[df["Status"] == "Online"])
        warning = len(df[df["Status"] == "Warning"])
        offline = len(df[df["Status"] == "Offline"])

        st.markdown(
            '<div class="section-title">Network Overview</div>',
            unsafe_allow_html=True
        )

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Devices", total_devices)

        with col2:
            st.metric("Online", online)

        with col3:
            st.metric("Warning", warning)

        with col4:
            st.metric("Offline", offline)

        st.divider()

        # DEVICE TABLE
        st.markdown(
            '<div class="section-title">Device List</div>',
            unsafe_allow_html=True
        )

        st.caption("Overview of registered network devices.")

        search = st.text_input(
            "Search devices",
            placeholder="Search device name or IP address..."
        )

        status_filter = st.selectbox(
            "Filter by status",
            ["All", "Online", "Warning", "Offline", "Unknown"]
        )

        filtered_df = df.copy()

        if search:
            filtered_df = filtered_df[
                filtered_df["Device"].astype(str).str.contains(
                    search, case=False, na=False
                )
                | filtered_df["IP Address"].astype(str).str.contains(
                    search, case=False, na=False
                )
            ]

        if status_filter != "All":
            filtered_df = filtered_df[
                filtered_df["Status"] == status_filter
            ]

        display_df = filtered_df.copy()

        display_df["CPU"] = display_df["CPU"].apply(
            lambda x: f"{x}%" if pd.notna(x) else "N/A"
        )

        display_df["Memory"] = display_df["Memory"].apply(
            lambda x: f"{x}%" if pd.notna(x) else "N/A"
        )

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

        # DEVICE DETAILS
        st.divider()

        st.markdown(
            '<div class="section-title">Device Details</div>',
            unsafe_allow_html=True
        )

        if not filtered_df.empty:

            selected_device = st.selectbox(
                "Select a device",
                filtered_df["Device"].tolist()
            )

            selected = filtered_df[
                filtered_df["Device"] == selected_device
            ].iloc[0]

            detail_col1, detail_col2 = st.columns(2)

            with detail_col1:

                st.markdown("#### Device Information")

                st.write("**Name:**", selected["Device"])
                st.write("**Type:**", selected["Type"])
                st.write("**IP Address:**", selected["IP Address"])
                st.write("**Location:**", selected["Location"])

                status = selected["Status"]

                if status == "Online":
                    st.success("Device is online.")

                elif status == "Warning":
                    st.warning("Device requires attention.")

                elif status == "Offline":
                    st.error("Device is offline.")

                else:
                    st.info("Device status is unknown.")

            with detail_col2:

                st.markdown("#### Resource Utilization")

                cpu = selected["CPU"]
                memory = selected["Memory"]

                if pd.notna(cpu):
                    cpu = float(cpu)
                    st.write(f"CPU Usage: {cpu}%")
                    st.progress(max(0, min(cpu / 100, 1)))
                else:
                    st.write("CPU Usage: N/A")

                if pd.notna(memory):
                    memory = float(memory)
                    st.write(f"Memory Usage: {memory}%")
                    st.progress(max(0, min(memory / 100, 1)))
                else:
                    st.write("Memory Usage: N/A")

        else:
            st.warning("No devices match your search.")

        # RAW DATA
        st.divider()

        with st.expander("View Raw Telemetry Data"):
            st.json(devices)

    # =================================================
    # DEVICES PAGE
    # =================================================

    elif page == "Devices":

        st.subheader("Registered Devices")

        st.write("All devices currently available to the monitoring system.")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    # =================================================
    # ANALYTICS PAGE
    # =================================================

    elif page == "Analytics":

        st.subheader("Device Analytics")

        chart_df = df.copy()

        chart_df["CPU"] = pd.to_numeric(
            chart_df["CPU"], errors="coerce"
        )

        chart_df["Memory"] = pd.to_numeric(
            chart_df["Memory"], errors="coerce"
        )

        chart_df = chart_df.set_index("Device")

        st.markdown("#### CPU Utilization")
        st.bar_chart(chart_df["CPU"])

        st.markdown("#### Memory Utilization")
        st.bar_chart(chart_df["Memory"])

        st.caption(
            "Charts display the available telemetry values."
        )

    # =================================================
    # SETTINGS PAGE
    # =================================================

    elif page == "Settings":

        st.subheader("Dashboard Settings")

        st.write("Device Health & Telemetry Alerting Dashboard")

        st.write("Current data source:")

        if is_demo:
            st.warning("Simulated development data")
        else:
            st.success("Application-provided telemetry data")

        st.write(f"Total registered devices: {len(df)}")

        st.caption(
            "Connection credentials should be managed "
            "through environment variables, not this page."
        )
