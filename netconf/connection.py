
import socket
from getpass import getpass
from ncclient import manager

# Cisco Catalyst 9000 Sandbox
HOST = "devnetsandboxiosxec9k.cisco.com"
PORT = 830

USERNAME = input("beltrane")
PASSWORD = getpass("b1&!Zq25j^Lp_&Tv")

try:
    print("\nResolving device hostname...")
    device_ip = socket.gethostbyname(HOST)
    print(f"Device IP: {device_ip}")

    print("\nConnecting to Cisco Catalyst 9000...")

    with manager.connect(
        host=device_ip,
        port=PORT,
        username=USERNAME,
        password=PASSWORD,
        hostkey_verify=False,
        device_params={"name": "iosxe"},
        timeout=30
    ) as connection:

        print("\nSUCCESS! NETCONF connection established.")

        print("\nServer capabilities:")
        for capability in connection.server_capabilities:
            print(capability)

        print("\nRetrieving running configuration...")

        result = connection.get_config(source="running")

        print("\nDevice configuration received!")
        print(str(result)[:2000])

except Exception as error:
    print("\nNETCONF CONNECTION FAILED!")
    print("Error:", error)
