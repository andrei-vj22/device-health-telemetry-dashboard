
import requests
import streamlit as st


WEBEX_API_URL = "https://webexapis.com/v1/messages"


def send_webex_alert(message):

    # Retrieve Webex credentials from Streamlit secrets.
    token = st.secrets.get("WEBEX_ACCESS_TOKEN")
    room_id = st.secrets.get("WEBEX_ROOM_ID")

    if not token:
        raise ValueError("Webex access token is missing.")

    if not room_id:
        raise ValueError("Webex room ID is missing.")

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    payload = {
        "roomId": room_id,
        "markdown": message
    }

    response = requests.post(
        WEBEX_API_URL,
        headers=headers,
        json=payload,
        timeout=15
    )

    if response.status_code not in (200, 201):
        raise RuntimeError(
            f"Webex API error {response.status_code}: "
            f"{response.text}"
        )

    return response.json()
