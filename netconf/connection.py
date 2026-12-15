
import os
import xml.etree.ElementTree as ET
import socket

from ncclient import manager


# ==========================================
# CISCO CATALYST 9000 NETCONF CONNECTION
# ==========================================

HOST = "devnetsandboxiosxec9k.cisco.com"
PORT = 830
DEFAULT_USERNAME = "beltrane"


# ==========================================
# XML HELPERS
# ==========================================

def local_name(tag):
    """Remove XML namespace from a tag."""
    return tag.split("}")[-1].split(":")[-1]


def find_text(root, tag_names):
    """Find the first matching XML element text."""
    if isinstance(tag_names, str):
        tag_names = [tag_names]

    for element in root.iter():
        if local_name(element.tag) in tag_names:
            if element.text and element.text.strip():
                return element.text.strip()

    return None


def find_number(root, tag_names):
    """Find a numeric value in an XML response."""
    value = find_text(root, tag_names)

    if value is None:
        return None

    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def retrieve_filter(connection, xml_filter):
    """Retrieve filtered operational data."""
    try:
        result = connection.get(
            filter=("subtree", xml_filter)
        )
        return ET.fromstring(result.data_xml)

    except Exception as error:
        print(f"NETCONF data retrieval warning: {error}")
        return None


# ==========================================
# DEVICE HOSTNAME
# ==========================================

def get_hostname(config_xml):

    hostname = find_text(config_xml, "hostname")

    return hostname or "Cisco Catalyst 9000"


# ==========================================
# INTERFACE TELEMETRY
# ==========================================

def get_interfaces(connection):

    interface_filter = """
    <interfaces-state
        xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
        <interface>
            <name/>
            <admin-status/>
            <oper-status/>
            <speed/>
        </interface>
    </interfaces-state>
    """

    root = retrieve_filter(connection, interface_filter)

    interfaces = []

    if root is None:
        return interfaces

    for element in root.iter():

        if local_name(element.tag) != "interface":
            continue

        interface_name = find_text(element, "name")

        if not interface_name:
            continue

        interfaces.append({
            "name": interface_name,
            "admin_status": find_text(element, "admin-status") or "unknown",
            "oper_status": find_text(element, "oper-status") or "unknown",
            "speed": find_text(element, "speed") or "N/A"
        })

    return interfaces


# ==========================================
# CPU TELEMETRY
# ==========================================

def get_cpu_usage(connection):

    cpu_filter = """
    <cpu-usage
        xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-process-cpu-oper">
        <cpu-utilization/>
    </cpu-usage>
    """

    root = retrieve_filter(connection, cpu_filter)

    if root is None:
        return None

    # IOS XE commonly provides a five-second CPU utilization value.
    value = find_number(
        root,
        ["five-seconds", "five-seconds-percent"]
    )

    if value is None:
        value = find_number(
            root,
            ["total", "cpu-utilization"]
        )

    if value is not None and 0 <= value <= 100:
        return round(value, 2)

    return None


# ==========================================
# MEMORY TELEMETRY
# ==========================================

def get_memory_usage(connection):

    memory_filter = """
    <memory-statistics
        xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-memory-oper">
        <memory-statistic/>
    </memory-statistics>
    """

    root = retrieve_filter(connection, memory_filter)

    if root is None:
        return None

    used = find_number(root, ["used-memory"])
    free = find_number(root, ["free-memory"])

    if used is None or free is None:
        return None

    total = used + free

    if total <= 0:
        return None

    return round((used / total) * 100, 2)


# ==========================================
# MAIN TELEMETRY FUNCTION
# ==========================================

def get_device_telemetry(username=None, password=None):

    username = (
        username
        or os.getenv("NETCONF_USERNAME")
        or DEFAULT_USERNAME
    )

    password = password or os.getenv("NETCONF_PASSWORD")

    if not password:
        raise ValueError(
            "NETCONF password is missing. "
            "Configure NETCONF_PASSWORD or Streamlit secrets."
        )

    telemetry = {
        "device_name": "Cisco Catalyst 9000",
        "device_ip": socket.gethostbyname(HOST),
        "connection_status": "Disconnected",
        "cpu_usage": None,
        "memory_usage": None,
        "interface_status": "UNKNOWN",
        "total_interfaces": 0,
        "interfaces_up": 0,
        "interfaces_down": 0,
        "interfaces": [],
        "server_capabilities": [],
        "running_configuration": None
    }

    print("Connecting to Cisco Catalyst 9000...")

    with manager.connect(
        host=HOST,
        port=PORT,
        username=username,
        password=password,
        hostkey_verify=False,
        device_params={"name": "iosxe"},
        timeout=30,
        allow_agent=False,
        look_for_keys=False
    ) as connection:

        telemetry["connection_status"] = "Connected"

        telemetry["server_capabilities"] = [
            str(capability)
            for capability in connection.server_capabilities
        ]

        # Retrieve running configuration
        config_result = connection.get_config(
            source="running"
        )

        config_xml = ET.fromstring(config_result.data_xml)

        telemetry["device_name"] = get_hostname(config_xml)

        telemetry["running_configuration"] = (
            config_result.data_xml
        )

        # Retrieve interfaces
        interfaces = get_interfaces(connection)

        telemetry["interfaces"] = interfaces
        telemetry["total_interfaces"] = len(interfaces)

        telemetry["interfaces_up"] = sum(
            1 for interface in interfaces
            if interface["oper_status"].lower() == "up"
        )

        telemetry["interfaces_down"] = sum(
            1 for interface in interfaces
            if interface["oper_status"].lower() == "down"
        )

        if interfaces:
            if telemetry["interfaces_up"] == len(interfaces):
                telemetry["interface_status"] = "UP"
            elif telemetry["interfaces_up"] > 0:
                telemetry["interface_status"] = "PARTIAL"
            else:
                telemetry["interface_status"] = "DOWN"

        # Retrieve CPU and memory
        telemetry["cpu_usage"] = get_cpu_usage(connection)
        telemetry["memory_usage"] = get_memory_usage(connection)

    print("NETCONF telemetry retrieval completed.")

    return telemetry
