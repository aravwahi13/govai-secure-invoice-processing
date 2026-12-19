import time

import requests
import streamlit as st

st.set_page_config(page_title="GovAI", page_icon="G", layout="wide")
st.markdown("""<style>
main { background: #f7f9fc; } .block-container { max-width: 980px; padding-top: 2.5rem; }
div[data-testid='stMetric'] { background: white; padding: 1rem; border-radius: .6rem; }
</style>""", unsafe_allow_html=True)

API = st.sidebar.text_input("API address", "http://localhost:8000/api/v1")
st.session_state.api_address = API
st.sidebar.title("GovAI")
st.sidebar.caption("Governed invoice processing")
st.title("Invoice workspace")
st.caption("Upload a PDF, run the governed checks, and inspect the decision.")

if "token" not in st.session_state:
    st.session_state.token = ""

if not st.session_state.token:
    st.subheader("Sign in")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password", help="At least 12 characters")
    left, right = st.columns(2)
    if left.button("Register", use_container_width=True):
        response = requests.post(f"{API}/auth/register", json={"email": email, "password": password}, timeout=10)
        st.success("Account created. Sign in now.") if response.ok else st.error(response.text)
    if right.button("Sign in", type="primary", use_container_width=True):
        response = requests.post(f"{API}/auth/login", json={"email": email, "password": password}, timeout=10)
        if response.ok:
            st.session_state.token = response.json()["access_token"]
            st.rerun()
        st.error(response.text) if not response.ok else None
    st.stop()

headers = {"Authorization": f"Bearer {st.session_state.token}"}
uploaded = st.file_uploader("Invoice PDF", type=["pdf"], help="Use a native-text PDF. Scanned OCR PDFs are the next extension.")
if uploaded and st.button("Upload and process", type="primary"):
    response = requests.post(f"{API}/documents", headers=headers, files={"file": (uploaded.name, uploaded.getvalue(), "application/pdf")}, timeout=20)
    if not response.ok:
        st.error(response.text); st.stop()
    document_id = response.json()["id"]
    requests.post(f"{API}/documents/{document_id}/process", headers=headers, timeout=10)
    with st.spinner("Running privacy, extraction, validation, risk, and policy checks..."):
        for _ in range(20):
            time.sleep(.5)
            result = requests.get(f"{API}/documents/{document_id}/result", headers=headers, timeout=10).json()
            if result["status"] in {"done", "failed"}: break
    if result["status"] != "done":
        st.error("Processing did not complete."); st.stop()
    data = result["result"]
    decision, risk, invoice = data["decision"], data["risk"], data["invoice"]
    st.success(f"Decision: {decision['decision']}")
    one, two, three = st.columns(3)
    one.metric("Risk", f"{risk['score']}/100", risk["level"])
    two.metric("Vendor", invoice.get("vendor_name") or "Not extracted")
    three.metric("Total", f"{invoice.get('currency', 'INR')} {invoice.get('total')}")
    st.subheader("Why")
    st.write(decision["explanation"])
    st.json({"validation": data["validation"], "privacy": data["privacy"], "trace": data["trace"]})

if st.sidebar.button("Sign out"):
    st.session_state.token = ""
    st.rerun()
