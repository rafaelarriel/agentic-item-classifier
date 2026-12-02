import pytest
from fastapi.testclient import TestClient

from app.catalog_api import app
from app.services.category_repository import CategoryRepository


def test_catalog_confirms_category_deletion(monkeypatch: pytest.MonkeyPatch) -> None:
    async def delete_existing_category(_: CategoryRepository, category_id: str) -> bool:
        return category_id == "books"

    monkeypatch.setattr(CategoryRepository, "delete_category", delete_existing_category)

    with TestClient(app) as client:
        deleted = client.delete("/categories/books")
        assert client.delete("/categories/missing").status_code == 404

    assert deleted.status_code == 200
    assert deleted.json() == {"message": "Categoria excluída com sucesso"}


def test_catalog_protects_the_fallback_category() -> None:
    with TestClient(app) as client:
        response = client.delete("/categories/other")

    assert response.status_code == 409


def test_catalog_rejects_category_edit_with_a_new_id() -> None:
    with TestClient(app) as client:
        response = client.patch("/categories/books", json={"id": "media", "name": "Livros"})

    assert response.status_code == 422
