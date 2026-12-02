"""Ponto de entrada ASGI da API FastAPI."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.errors import service_error_handler
from app.api.routes.classifier import router as classifier_router
from app.api.routes.health import router as health_router
from app.core.config import get_settings
from app.core.exceptions import ClassifierError
from app.core.logging import configure_logging


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Configura recursos leves; conexões MCP são abertas por chamada."""

    configure_logging(get_settings().log_level)
    yield


app = FastAPI(
    title="Agentic Item Classifier",
    version="0.1.0",
    description="Classificação em lote com LangChain, OpenAI e MCP.",
    lifespan=lifespan,
)
app.include_router(health_router)
app.include_router(classifier_router)
app.add_exception_handler(ClassifierError, service_error_handler)
