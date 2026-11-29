from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from backend.app.api.documents import router as documents_router
from backend.app.core.database import check_database_connection
from backend.app.core.init_db import create_tables
from backend.app.api.invoices import router as invoices_router
from backend.app.api.purchase_orders import router as purchase_orders_router
from backend.app.api.reconciliation import router as reconciliation_router
from backend.app.api.retrieval import router as retrieval_router
from backend.app.api.rag import router as rag_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


app = FastAPI(
    title="SupplyChain AI",
    description="AI-powered supplier document processing and reconciliation platform",
    version="0.2.0",
    lifespan=lifespan,
)

app.include_router(documents_router)
app.include_router(invoices_router)
app.include_router(purchase_orders_router)
app.include_router(reconciliation_router)
app.include_router(retrieval_router)
app.include_router(rag_router)

@app.get("/")
def root():
    return {
        "message": "Welcome to SupplyChain AI",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "SupplyChain AI",
    }


@app.get("/health/db")
def database_health_check():
    try:
        check_database_connection()
        return {
            "status": "healthy",
            "database": "connected",
        }
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed",
        ) from exc
