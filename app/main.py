from fastapi import FastAPI
from fastapi.responses import ORJSONResponse

from app.config import settings, ensure_dirs
from app.utils.app_logger import setup_logging
from app.api.middleware.request_logging import RequestLoggingMiddleware
from app.api.middleware.security_middleware import SecurityMiddleware
from app.api.middleware.error_handlers import unhandled_exception_handler
from app.api.middleware.rate_limit_middleware import RateLimitMiddleware
from app.api.v1.routes.api import api_router
from app.core.llm.deps import groq_client

from app.core.security.rate_limit import InMemoryRateLimiter, RateLimitConfig


def create_app() -> FastAPI:
    #logging(to capture any startup logs)
    setup_logging(settings.log_level)

    #make sure required directories exist
    ensure_dirs()

    #create FastAPI app
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        default_response_class=ORJSONResponse,
    )
    limiter = InMemoryRateLimiter(RateLimitConfig(requests=40, window_seconds=60))
   
    # #add middleware
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(SecurityMiddleware, limiter=limiter)
    app.add_middleware(RateLimitMiddleware)
    # global exception handler
    app.add_exception_handler(Exception, unhandled_exception_handler)
    #include API routes
    app.include_router(api_router, prefix="/api/v1")

    @app.on_event("shutdown")
    async def shutdown_event():
        await groq_client.aclose()  


    return app

app=create_app()