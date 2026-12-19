import streamlit as st

st.set_page_config(page_title="Results", page_icon="G", layout="wide")
st.title("Processing result")
result = st.session_state.get("latest_result")
if not result:
    st.info("Upload and process an invoice first.")
    st.page_link("pages/1_Upload.py", label="Go to Upload", icon="←")
    st.stop()

decision, risk, invoice = result["decision"], result["risk"], result["invoice"]
st.success(f"Decision: {decision['decision']}")
one, two, three = st.columns(3)
one.metric("Risk score", f"{risk['score']}/100", risk["level"])
two.metric("Vendor", invoice.get("vendor_name") or "Not extracted")
three.metric("Total", f"{invoice.get('currency', 'INR')} {invoice.get('total')}")
st.subheader("Policy explanation")
st.write(decision["explanation"])
st.subheader("Validation, privacy, and pipeline trace")
st.json({"validation": result["validation"], "privacy": result["privacy"], "trace": result["trace"]})
