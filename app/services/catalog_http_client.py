"""Cliente HTTP do serviço de catálogo."""

from typing import TypeVar

import httpx
from pydantic import TypeAdapter, ValidationError

from app.core.config import Settings
from app.core.exceptions import CatalogUnavailableError
from app.schemas.classifier import Category, CategoryId

T = TypeVar("T")
category_id_schema: TypeAdapter[str] = TypeAdapter(CategoryId)
categories_schema: TypeAdapter[list[Category]] = TypeAdapter(list[Category])
examples_schema: TypeAdapter[list[str]] = TypeAdapter(list[str])


class CatalogHttpClient:
    def __init__(self, settings: Settings) -> None:
        self._url = str(settings.catalog_api_url)

    async def list_categories(self) -> list[Category]:
        return await self._get("categories", categories_schema)

    async def get_category_examples(self, category_id: str) -> list[str]:
        try:
            category_id = category_id_schema.validate_python(category_id)
        except ValidationError:
            return []
        return await self._get(f"categories/{category_id}/examples", examples_schema)

    async def _get(self, path: str, schema: TypeAdapter[T]) -> T:
        try:
            async with httpx.AsyncClient(base_url=self._url, timeout=5.0) as client:
                response = await client.get(path)
                response.raise_for_status()
                return schema.validate_json(response.content)
        except (httpx.HTTPError, ValidationError) as exc:
            raise CatalogUnavailableError("Não foi possível acessar a API de catálogo") from exc
