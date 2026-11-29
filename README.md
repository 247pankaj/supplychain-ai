# 📦 SupplyChain AI

**AI-powered Supplier Document Intelligence**

SupplyChain AI is an AI-powered document processing platform designed to help businesses extract, understand, and reconcile information from supplier documents.

It combines Python, FastAPI, PostgreSQL, Gemini LLMs, vector embeddings, and Retrieval-Augmented Generation (RAG) to transform unstructured supplier documents into searchable and actionable information.

## 🚀 Features

### Document Processing
- Upload supplier documents through a web interface.
- Extract text from PDF and Excel documents.
- Store document metadata in PostgreSQL.
- Prevent duplicate uploads using file hashing.

### AI-Powered Invoice Extraction
- Extract structured invoice information using Google Gemini.
- Validate extracted invoice data using Pydantic.
- Support configurable extraction providers.
- Extract invoice numbers, dates, supplier details, currencies, totals, and line items.

### Purchase Order Reconciliation
- Compare invoice information against purchase orders.
- Validate supplier, PO reference, currency, totals, quantities, and prices.
- Identify missing or mismatched line items.
- Return structured reconciliation results.

### Retrieval-Augmented Generation (RAG)
- Split document text into searchable chunks.
- Generate vector embeddings using Gemini.
- Store embeddings in PostgreSQL with pgvector.
- Retrieve semantically relevant document content.
- Generate answers using Gemini based on retrieved document context.
- Return supporting document sources with answers.

### Web Interface
- Built with Streamlit.
- Upload supplier documents.
- Trigger document extraction.
- Ask questions about uploaded documents.
- Display AI answers and supporting source content.

## 🏗️ Architecture

```text
                 Streamlit Frontend
                         |
                         v
                   FastAPI Backend
                         |
          +--------------+--------------+
          |              |              |
          v              v              v
    Document        Invoice          RAG
    Processing      Extraction       Pipeline
          |              |              |
          v              v              v
     PDF/Excel        Gemini       Text Chunking
     Extraction       LLM          & Embeddings
          |              |              |
          +--------------+--------------+
                         |
                         v
                    PostgreSQL
                      + pgvector
```

## 🛠️ Technology Stack

| Area | Technology |
|---|---|
| Programming Language | Python |
| Backend API | FastAPI |
| Frontend | Streamlit |
| Database | PostgreSQL |
| Vector Database | pgvector |
| ORM | SQLAlchemy |
| Data Validation | Pydantic |
| LLM | Google Gemini |
| Embeddings | Gemini Embedding API |
| Document Processing | PDF and Excel extraction libraries |
| Containerization | Docker |
| Testing | pytest |
| Version Control | Git and GitHub |

## 📁 Project Structure

```text
supplychain-ai/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   │
│   └── tests/
│
├── frontend/
│   └── app.py
│
├── infrastructure/
│
├── sample_documents/
│
├── requirements.txt
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## ⚙️ Getting Started

### Prerequisites

- Python 3.13
- Docker Desktop
- Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/247pankaj/supplychain-ai.git
cd supplychain-ai
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
DATABASE_URL=postgresql+psycopg://supplychain_user:local_dev_password@localhost:5432/supplychain
GEMINI_API_KEY=your_gemini_api_key
INVOICE_EXTRACTION_PROVIDER=gemini
```

Replace the API key placeholder with your own Gemini API key.

Never commit `.env` or expose API keys publicly.

### 5. Start PostgreSQL

```bash
docker compose up -d
```

Enable the pgvector extension:

```bash
docker exec -it supplychain-postgres psql -U supplychain_user -d supplychain -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

### 6. Start the FastAPI backend

```bash
uvicorn backend.app.main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

### 7. Start the Streamlit frontend

Open a second terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/app.py
```

Open:

http://localhost:8501

## 🧪 Running Tests

Run the complete test suite:

```bash
pytest -v
```

The project currently has **98 passing automated tests**.

## 🔌 Main API Endpoints

| Endpoint | Purpose |
|---|---|
| `POST /documents/upload` | Upload a supplier document |
| `POST /documents/{document_id}/extract` | Extract document information |
| `POST /invoices` | Process invoice data |
| `POST /purchase-orders` | Process purchase order data |
| `POST /reconciliation/invoices/{invoice_id}` | Reconcile an invoice |
| `POST /retrieval/search` | Search document chunks |
| `POST /rag/ask` | Ask questions about uploaded documents |

See the interactive Swagger documentation for request and response schemas.

## 🧠 AI Engineering Concepts Demonstrated

- LLM-powered structured information extraction.
- Prompt engineering and schema validation.
- Embedding generation and semantic search.
- Vector similarity search using pgvector.
- Retrieval-Augmented Generation (RAG).
- Evidence-backed AI responses.
- Modular service architecture.
- API integration and automated testing.

## 🔮 Future Enhancements

- Human-in-the-loop approval workflows.
- Agentic document processing and orchestration.
- Three-way invoice, purchase order, and goods receipt matching.
- Advanced exception management.
- Azure cloud deployment.
- Authentication and role-based access control.
- Production monitoring and observability.

## ⚠️ Project Status

This is a portfolio project under active development. It currently provides a working local MVP for document upload, invoice extraction, purchase order reconciliation, semantic retrieval, and RAG-based question answering.

Cloud deployment and advanced agentic workflows are planned enhancements, not currently implemented features.

## 👨‍💻 Author

Developed as a practical AI engineering portfolio project demonstrating the integration of enterprise software engineering, Python backend development, and Generative AI.