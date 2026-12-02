"""Ponto de entrada ASGI do serviço de catálogo."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.errors import service_error_handler
from app.api.routes.categories import router as categories_router
from app.api.routes.health import router as health_router
from app.core.config import get_catalog_settings
from app.core.exceptions import CatalogUnavailableError
from app.core.logging import configure_logging


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    configure_logging(get_catalog_settings().log_level)
    yield


app = FastAPI(title="Category Catalog", version="0.1.0", lifespan=lifespan)
app.include_router(health_router)
app.include_router(categories_router)
app.add_exception_handler(CatalogUnavailableError, service_error_handler)
