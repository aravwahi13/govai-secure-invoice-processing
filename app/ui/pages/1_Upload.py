import time

import requests
import streamlit as st

st.set_page_config(page_title="Upload invoice", page_icon="G", layout="wide")
st.title("Upload invoice")
st.caption("Upload a native-text PDF and send it through the governed processing pipeline.")

if not st.session_state.get("token"):
    st.warning("Sign in first from the Home page.")
    st.page_link("Home.py", label="Go to sign in", icon="←")
    st.stop()

api = st.session_state.get("api_address", "http://localhost:8000/api/v1")
headers = {"Authorization": f"Bearer {st.session_state.token}"}
file = st.file_uploader("Invoice PDF", type=["pdf"], help="Maximum 10 MB. Password-protected or active-content PDFs are rejected.")

if file:
    st.success(f"{file.name} is ready for processing.")
    if st.button("Submit and process invoice", type="primary", use_container_width=True):
        upload = requests.post(f"{api}/documents", headers=headers, files={"file": (file.name, file.getvalue(), "application/pdf")}, timeout=20)
        if not upload.ok:
            st.error(upload.text)
            st.stop()
        document_id = upload.json()["id"]
        start = requests.post(f"{api}/documents/{document_id}/process", headers=headers, timeout=10)
        if not start.ok:
            st.error(start.text)
            st.stop()
        with st.spinner("Processing invoice..."):
            for _ in range(30):
                time.sleep(.5)
                response = requests.get(f"{api}/documents/{document_id}/result", headers=headers, timeout=10)
                if response.ok and response.json()["status"] in {"done", "failed"}:
                    break
        payload = response.json()
        if payload["status"] == "done":
            st.session_state.latest_result = payload["result"]
            st.success("Processing complete. Open Results to inspect the decision.")
            st.page_link("pages/2_Results.py", label="View results", icon="→")
        else:
            st.error("Processing failed. Check the API terminal for the request ID and error details.")
