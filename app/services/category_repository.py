"""Persistência do catálogo no PostgreSQL."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from psycopg import AsyncConnection, Error
from psycopg.errors import UniqueViolation
from psycopg.rows import DictRow, dict_row

from app.core.config import CatalogSettings
from app.core.exceptions import CatalogUnavailableError, CategoryAlreadyExistsError
from app.schemas.classifier import Category


class CategoryRepository:
    def __init__(self, settings: CatalogSettings) -> None:
        self._settings = settings

    @asynccontextmanager
    async def _connect(self) -> AsyncIterator[AsyncConnection[DictRow]]:
        try:
            async with await AsyncConnection.connect(
                host=self._settings.postgres_host,
                port=self._settings.postgres_port,
                dbname=self._settings.postgres_db,
                user=self._settings.postgres_user,
                password=self._settings.postgres_password.get_secret_value(),
                connect_timeout=5,
                row_factory=dict_row,
            ) as connection:
                yield connection
        except UniqueViolation as exc:
            raise CategoryAlreadyExistsError("Já existe uma categoria com esse ID") from exc
        except Error as exc:
            raise CatalogUnavailableError(
                "Não foi possível acessar o catálogo de categorias"
            ) from exc

    async def list_categories(self) -> list[Category]:
        async with self._connect() as connection:
            cursor = await connection.execute("SELECT id, name FROM categories ORDER BY id")
            return [Category.model_validate(row) for row in await cursor.fetchall()]

    async def get_category(self, category_id: str) -> Category | None:
        async with self._connect() as connection:
            cursor = await connection.execute(
                "SELECT id, name FROM categories WHERE id = %s",
                (category_id,),
            )
            row = await cursor.fetchone()
            return Category.model_validate(row) if row else None

    async def get_category_examples(self, category_id: str) -> list[str]:
        async with self._connect() as connection:
            cursor = await connection.execute(
                "SELECT examples FROM categories WHERE id = %s",
                (category_id,),
            )
            row = await cursor.fetchone()
            return list(row["examples"]) if row else []

    async def create_category(self, category: Category) -> Category:
        async with self._connect() as connection:
            await connection.execute(
                "INSERT INTO categories (id, name) VALUES (%s, %s)",
                (category.id, category.name),
            )
        return category

    async def update_category(self, category_id: str, name: str) -> Category | None:
        async with self._connect() as connection:
            cursor = await connection.execute(
                "UPDATE categories SET name = %s WHERE id = %s RETURNING id, name",
                (name, category_id),
            )
            row = await cursor.fetchone()
            return Category.model_validate(row) if row else None

    async def delete_category(self, category_id: str) -> bool:
        async with self._connect() as connection:
            cursor = await connection.execute(
                "DELETE FROM categories WHERE id = %s",
                (category_id,),
            )
            return cursor.rowcount > 0
