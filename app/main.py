from fastapi import FastAPI

from app.api.routes import register_exception_handlers, router


app = FastAPI(
    title="台灣租屋法律 RAG API",
    description="針對押金、提前退租與修繕責任提供附法規來源的資訊。",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)
register_exception_handlers(app)
app.include_router(router)
