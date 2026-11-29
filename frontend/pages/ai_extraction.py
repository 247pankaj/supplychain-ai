import streamlit as st

st.title("🔍 AI Extraction")
st.caption("Review the results of supplier document extraction.")

result = st.session_state.get("extraction_result")

if not result:
    st.info(
        "No extraction results available. "
        "Go to Document Processing and upload and extract a document first."
    )
else:
    st.subheader("Document Information")

    st.write(
        f"**Filename:** {result.get('filename', st.session_state.get('document_filename', 'Unknown'))}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Processing Status",
        result.get("extraction_status", "Unknown"),
    )

    col2.metric(
        "Characters Extracted",
        result.get("character_count", 0),
    )

    col3.metric(
        "Document Chunks",
        result.get("chunk_count", 0),
    )

    st.divider()

    st.subheader("Extracted Document Content")

    extracted_text = result.get("extracted_text", "")

    if extracted_text:
        st.text_area(
            "Extracted text",
            value=extracted_text,
            height=400,
            disabled=True,
        )
    else:
        st.warning("No extracted text is available.")
