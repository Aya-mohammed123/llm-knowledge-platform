from fastapi import APIRouter
from app.api.v1.routes.health import router as health_router
from app.api.v1.routes.documents import router as documents_router
from app.api.v1.routes.extraction import router as extraction_router
from app.api.v1.routes.chunking import router as chunking_router
from app.api.v1.routes.indexing import router as indexing_router
from app.api.v1.routes.search import router as search_router
from app.api.v1.routes.bm25_indexing import router as bm25_indexing_router
from app.api.v1.routes.hybrid_search import router as hybrid_search_router
from app.api.v1.routes.retrieve import router as retrieve_router
from app.api.v1.routes.chat import router as chat_router
from .agents import router as agents_router
from app.api.v1.routes.metrics import router as metrics_router
api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(documents_router)
api_router.include_router(extraction_router)
api_router.include_router(chunking_router)
api_router.include_router(indexing_router)
api_router.include_router(search_router)
api_router.include_router(bm25_indexing_router)
api_router.include_router(hybrid_search_router)
api_router.include_router(retrieve_router)
api_router.include_router(chat_router)
api_router.include_router(agents_router)
api_router.include_router(metrics_router)
