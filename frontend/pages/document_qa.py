import streamlit as st
import requests

API_BASE_URL = "http://127.0.0.1:8000"

st.title("💬 Document Q&A")
st.caption("Ask questions about your uploaded supplier documents using AI.")

document_id = st.session_state.get("document_id")

if not document_id:
    st.info("Please upload a document first using Document Processing.")
else:
    filename = st.session_state.get("document_filename", "Selected document")
    st.success(f"Document selected: {filename}")
    st.caption("AI answers are based only on the selected document.")

    st.divider()

    st.subheader("Ask a Question")

    question = st.text_area(
        "Enter your question",
        placeholder="Example: What is the grand total of this invoice?",
        height=100,
    )

    if st.button("Ask SupplyChain AI", type="primary"):
        if not question.strip():
            st.warning("Please enter a question.")
        else:
            try:
                with st.spinner("Searching documents and generating an answer..."):
                    response = requests.post(
                        f"{API_BASE_URL}/rag/ask",
                        json={
                            "question": question,
                            "limit": 5,
                            "document_id": document_id,
                        },
                        timeout=120,
                    )

                    response.raise_for_status()
                    result = response.json()

                st.subheader("AI Answer")
                st.markdown(result["answer"])

                st.divider()
                st.subheader("Source Evidence")

                sources = result.get("sources", [])

                if sources:
                    for index, source in enumerate(sources, start=1):
                        with st.expander(f"Source {index}"):
                            st.write(
                                f"**Document ID:** {source['document_id']}"
                            )
                            st.write(
                                f"**Chunk:** {source['chunk_index']}"
                            )
                            st.write(source["content"])
                else:
                    st.info("No source evidence was returned.")

            except requests.RequestException as exc:
                st.error(f"Unable to get an answer: {exc}")
