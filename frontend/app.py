import requests
import streamlit as st

API_BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="SupplyChain AI",
    page_icon="📦",
    layout="wide",
)

st.title("📦 SupplyChain AI")
st.subheader("AI-powered Supplier Document Intelligence")

st.markdown(
    """
    Upload supplier documents, extract invoice information,
    reconcile invoices with purchase orders, and ask questions
    using AI-powered document search.
    """
)

st.divider()

st.header("📄 Upload Supplier Document")

uploaded_file = st.file_uploader(
    "Choose a supplier document",
    type=["pdf", "xlsx", "xls"],
)

if uploaded_file is not None:
    st.write(f"Selected file: **{uploaded_file.name}**")

    if st.button("Upload Document", type="primary"):
        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                uploaded_file.type,
            )
        }

        try:
            response = requests.post(
                f"{API_BASE_URL}/documents/upload",
                files=files,
                timeout=60,
            )

            if response.status_code == 201:
                result = response.json()

                st.success("Document uploaded successfully!")

                st.session_state["document_id"] = result["id"]
                st.session_state["document_filename"] = uploaded_file.name

                st.json(result)

            else:
                error_data = response.json()
                detail = error_data.get("detail", {})

            if isinstance(detail, dict) and "existing_document_id" in detail:
                st.warning("This document was already uploaded.")

                st.session_state["document_id"] = detail["existing_document_id"]
                st.session_state["document_filename"] = uploaded_file.name

                st.info("Using the previously uploaded document.")
            else:
                st.error(f"Upload failed: {response.text}")

        except requests.RequestException as exc:
            st.error(f"Could not connect to backend: {exc}")

    
if "document_id" in st.session_state:
    st.divider()
    st.header("🔍 Extract Document Information")

    st.write(
        f"Uploaded document: **{st.session_state['document_filename']}**"
    )

    if st.button("Extract Document", type="primary"):
        document_id = st.session_state["document_id"]

        try:
            response = requests.post(
                f"{API_BASE_URL}/documents/{document_id}/extract",
                timeout=180,
            )

            if response.status_code == 200:
                result = response.json()

                st.success("Document extracted successfully!")

                st.subheader("Extraction Summary")

                col1, col2, col3 = st.columns(3)

                col1.metric("Processing Status", result["extraction_status"])
                col2.metric("Characters Extracted", result["character_count"])
                col3.metric("Document Chunks", result["chunk_count"])

                with st.expander("View Extracted Document Text"):
                    st.text(result["extracted_text"])

            else:
                st.error(f"Extraction failed: {response.text}")

        except requests.RequestException as exc:
            st.error(f"Could not connect to backend: {exc}")


if "document_id" in st.session_state:
    st.divider()
    st.header("💬 Ask Your Documents")

    question = st.text_input(
        "Ask a question about your uploaded documents",
        placeholder="What is the grand total of invoice INV-2026-001?",
    )

    if st.button("Ask AI", type="primary"):
        if not question.strip():
            st.warning("Please enter a question.")
        else:
            try:
                response = requests.post(
                    f"{API_BASE_URL}/rag/ask",
                    json={
                        "question": question,
                        "limit": 5,
                    },
                    timeout=180,
                )

                if response.status_code == 200:
                    result = response.json()

                    st.subheader("AI Answer")
                    st.write(result["answer"])

                    st.subheader("Supporting Sources")

                    for index, source in enumerate(result["sources"], start=1):
                        with st.expander(f"Source {index}"):
                            st.write(source["content"])
                            st.caption(
                                f"Document ID: {source['document_id']}"
                            )
                else:
                    st.error(f"Question failed: {response.text}")

            except requests.RequestException as exc:
                st.error(f"Could not connect to backend: {exc}")
