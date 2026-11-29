import streamlit as st
import requests

API_BASE_URL = "http://127.0.0.1:8000"

st.title("📄 Document Processing")
st.caption("Upload supplier documents and extract their contents.")


# Upload section
st.subheader("Upload Document")

uploaded_file = st.file_uploader(
    "Choose a PDF or Excel document",
    type=["pdf", "xlsx", "xls"],
)

if uploaded_file is not None:
    if st.button("Upload Document", type="primary"):
        try:
            response = requests.post(
                f"{API_BASE_URL}/documents/upload",
                files={
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type,
                    )
                },
                timeout=60,
            )

            if response.status_code == 409:
                data = response.json()["detail"]

                if isinstance(data, dict) and data.get("existing_document_id"):
                    st.session_state["document_id"] = data["existing_document_id"]
                    st.session_state["document_filename"] = uploaded_file.name
                    st.session_state.pop("extraction_result", None)

                    st.info(
                        "This document was already uploaded. "
                        "Existing document selected."
                    )
                else:
                    st.error(
                        "Document already exists, but its ID could not be retrieved."
                    )

            else:
                response.raise_for_status()
                result = response.json()

                st.session_state["document_id"] = result["id"]
                st.session_state["document_filename"] = uploaded_file.name
                st.session_state.pop("extraction_result", None)

                st.success("Document uploaded successfully!")

        except requests.RequestException as exc:
            st.error(f"Upload failed: {exc}")


# Current document
st.divider()
st.subheader("Selected Document")

document_id = st.session_state.get("document_id")

if document_id:
    st.info(
        f"Selected: {st.session_state.get('document_filename', 'Document')}"
    )

    if st.button("Extract Document Text", type="primary"):
        try:
            response = requests.post(
                f"{API_BASE_URL}/documents/{document_id}/extract",
                timeout=120,
            )
            response.raise_for_status()

            result = response.json()
            st.session_state["extraction_result"] = result

            st.success("Document extracted successfully!")

        except requests.RequestException as exc:
            st.error(f"Extraction failed: {exc}")

else:
    st.info("Upload a document to get started.")

# Extraction results
result = st.session_state.get("extraction_result")

if result:
    st.divider()
    st.subheader("Extraction Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Processing Status", result["extraction_status"])
    col2.metric("Characters Extracted", result["character_count"])
    col3.metric("Document Chunks", result["chunk_count"])

    with st.expander("View Extracted Document Text"):
        st.text(result["extracted_text"])
