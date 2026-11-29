import streamlit as st
import requests

API_BASE_URL = "http://127.0.0.1:8000"

st.title("🔗 Invoice Reconciliation")
st.caption("Compare supplier invoices against purchase orders.")

st.subheader("Reconciliation")

st.write(
    "Enter the invoice ID to compare it with its associated purchase order."
)

invoice_id = st.text_input(
    "Invoice ID",
    placeholder="Enter the invoice UUID",
    help="Use the database invoice ID, not the invoice number printed on the document.",
)

if st.button("Reconcile Invoice", type="primary"):
    if not invoice_id.strip():
        st.warning("Please enter an invoice ID.")
    else:
        try:
            with st.spinner("Comparing invoice and purchase order..."):
                response = requests.post(
                    f"{API_BASE_URL}/reconciliation/invoices/{invoice_id.strip()}",
                    timeout=60,
                )

                response.raise_for_status()
                result = response.json()

            st.divider()
            st.subheader("Reconciliation Result")

            status = result.get("status", "unknown")

            if status == "matched":
                st.success("Invoice and purchase order matched successfully!")
            else:
                st.warning("Discrepancies found. Review the details below.")

            col1, col2 = st.columns(2)

            col1.metric("Invoice ID", result.get("invoice_id", "Unknown"))
            col2.metric(
                "Purchase Order ID",
                result.get("purchase_order_id", "Unknown"),
            )

            discrepancies = result.get("discrepancies", [])

            st.subheader("Discrepancies")

            if discrepancies:
                for index, discrepancy in enumerate(discrepancies, start=1):
                    st.warning(f"{index}. {discrepancy}")
            else:
                st.success("No discrepancies found.")

        except requests.HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 404:
                st.error("Invoice not found. Check that you entered the correct invoice UUID.")
            else:
                st.error(f"Reconciliation failed: {exc}")

        except requests.RequestException as exc:
            st.error(f"Unable to connect to the API: {exc}")
