from fastapi import FastAPI
from app.config import settings
from app.api.routes import router as api_router

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        description="AI Code Review Assistant using LLMs and RAG"
    )

    # Include routers
    app.include_router(api_router, prefix=settings.API_PREFIX)

    @app.get("/", tags=["Root"])
    async def root():
        return {
            "message": f"Welcome to the {settings.PROJECT_NAME} API",
            "docs_url": "/docs",
            "health_check": f"{settings.API_PREFIX}/health"
        }

    return app

app = create_app()