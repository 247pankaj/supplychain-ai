import streamlit as st

st.set_page_config(
    page_title="SupplyChain AI | Document Intelligence",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Blue and white application theme
st.markdown(
    """
    <style>
    .stApp {
        background-color: #F4F7FC;
    }

    [data-testid="stHeader"] {
        background-color: #F4F7FC;
    }

    [data-testid="stSidebar"] {
        background-color: #102A43;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }

    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }

    div.stButton > button {
        background-color: #1769AA;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Define application pages
document_processing = st.Page(
    "pages/document_processing.py",
    title="Document Processing",
    icon="📄",
    default=True,
)

ai_extraction = st.Page(
    "pages/ai_extraction.py",
    title="AI Extraction",
    icon="🔍",
)

document_qa = st.Page(
    "pages/document_qa.py",
    title="Document Q&A",
    icon="💬",
)

reconciliation = st.Page(
    "pages/reconciliation.py",
    title="Reconciliation",
    icon="🔗",
)

# Display native Streamlit navigation
navigation = st.navigation(
    {
        "Workspace": [
            document_processing,
            ai_extraction,
            document_qa,
            reconciliation,
        ]
    }
)

navigation.run()
