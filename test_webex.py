
import streamlit as st
from alerts.webex import send_webex_alert

st.title("Webex Integration Test")

st.write("Click the button below to test your Webex bot.")

if st.button("Send Test Notification"):
    try:
        result = send_webex_alert(
            "**Device Health Monitor Test**\n\n"
            "Webex integration is working successfully!"
        )

        st.success("Webex message sent successfully!")
        st.write("Message ID:", result.get("id"))

    except Exception as error:
        st.error(f"Webex test failed: {error}")
