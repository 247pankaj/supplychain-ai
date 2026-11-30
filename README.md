# 📦 SupplyChain AI

**AI-Powered Supplier Document Intelligence and Reconciliation**

SupplyChain AI is a Python-based document intelligence platform that helps businesses process supplier documents, extract structured information, search document content using natural language, and reconcile invoices against purchase orders.

The platform combines **Google Gemini, Retrieval-Augmented Generation (RAG), vector embeddings, FastAPI, PostgreSQL, and pgvector** to transform unstructured supplier documents into searchable and actionable business information.

It demonstrates practical AI engineering alongside enterprise backend development, data validation, and deterministic business-rule processing.

## Application Screenshots

### Document Q&A — AI-powered question answering

Ask questions about an uploaded supplier document and receive answers grounded in its content.

![Document Q&A](docs/screenshots/document-qa.png)

### Source Evidence — Traceable AI responses

View the source evidence used by the AI to generate its answer, helping users verify the information.

![Source Evidence](docs/screenshots/document-qa-evidence.png)

## 🚀 Features

### 1. Document Processing
- Upload PDF and Excel supplier documents through a Streamlit interface.
- Extract text from PDF and Excel files.
- Store document metadata in PostgreSQL.
- Prevent duplicate uploads using file hashing.
- Split extracted content into searchable document chunks.

### 2. AI-Powered Invoice Extraction
- Extract structured invoice information using Google Gemini.
- Validate extracted data using Pydantic schemas.
- Support configurable invoice extraction providers.
- Extract invoice numbers, dates, supplier details, currencies, totals, tax amounts, and line items.

### 3. Invoice–Purchase Order Reconciliation
- Match invoices with their associated purchase orders.
- Validate supplier names, PO references, currencies, subtotals, quantities, and prices.
- Identify unexpected or missing line items.
- Generate structured discrepancy reports.
- Use deterministic Python business rules for reconciliation rather than relying on an LLM to perform financial comparisons.

### 4. Retrieval-Augmented Generation (RAG)
- Split extracted document text into searchable chunks.
- Generate vector embeddings using Google's Gemini Embedding API.
- Store embeddings in PostgreSQL using pgvector.
- Retrieve semantically relevant document content using vector similarity.
- Generate natural-language answers using Gemini and retrieved document context.
- Restrict retrieval to a selected document when document-scoped Q&A is requested.
- Return supporting source content alongside AI-generated answers.
- Handle questions when the requested information is not present in the retrieved context.

### 5. Streamlit Web Interface
Four application sections:
- **Document Processing:** Upload and extract supplier documents.
- **AI Extraction:** Review extracted document content.
- **Document Q&A:** Ask natural-language questions about a selected document.
- **Reconciliation:** Compare invoice records against purchase orders and review discrepancies.

## 🏗️ Architecture

```text
                  Streamlit Frontend
                          |
                          v
                    FastAPI Backend
                          |
          +---------------+---------------+
          |               |               |
          v               v               v
    Document          Invoice           RAG
    Processing        Extraction        Pipeline
          |               |               |
          v               v               v
     PDF / Excel       Gemini LLM     Text Chunking
     Extraction        Extraction     & Embeddings
          |               |               |
          |               |               v
          |               |          Semantic Search
          |               |          (pgvector)
          |               |               |
          +---------------+---------------+
                          |
                          v
                     PostgreSQL
                          |
                          v
                 Reconciliation Engine
                 (Deterministic Rules)
```

## 🛠️ Technology Stack

| Area | Technology |
|---|---|
| Language | Python 3.13 |
| Backend | FastAPI |
| Frontend | Streamlit |
| Database | PostgreSQL |
| Vector Search | pgvector |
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
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   └── tests/
├── frontend/
│   ├── app.py
│   └── pages/
├── infrastructure/
├── sample_documents/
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

Create a `.env` file in the project root using `.env.example` as a template.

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

Enable pgvector if it is not already enabled:

```bash
docker exec -it supplychain-postgres psql -U supplychain_user -d supplychain -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

### 6. Start the FastAPI backend

```bash
uvicorn backend.app.main:app --reload
```

Swagger API documentation:

http://127.0.0.1:8000/docs

### 7. Start the Streamlit frontend

Open another terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/app.py
```

Open the application:

http://localhost:8501

## 🧪 Running Tests

Run the backend test suite:

```bash
pytest backend/tests/ -v
```

**Latest verified result: 102 passed, 5 warnings.**

The warnings are existing non-blocking dependency deprecation warnings.

## 🔌 Main API Endpoints

| Endpoint | Purpose |
|---|---|
| `POST /documents/upload` | Upload a supplier document |
| `GET /documents` | List uploaded documents |
| `GET /documents/{document_id}` | Get document details |
| `POST /documents/{document_id}/extract` | Extract document text |
| `POST /documents/{document_id}/process-invoice` | Extract and persist invoice data |
| `GET /invoices` | List processed invoices |
| `GET /invoices/{invoice_id}` | Get invoice details |
| `POST /purchase-orders/documents/{document_id}/process-purchase-order` | Process a purchase order |
| `POST /reconciliation/invoices/{invoice_id}` | Reconcile an invoice against a purchase order |
| `POST /retrieval/search` | Search document chunks using semantic similarity |
| `POST /rag/ask` | Ask questions using retrieval-augmented generation |

Interactive API documentation is available through FastAPI Swagger at `/docs`.
