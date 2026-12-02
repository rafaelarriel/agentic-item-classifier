"""Rotas de gerenciamento do catálogo de categorias."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.config import CatalogSettings, get_catalog_settings
from app.core.exceptions import CategoryAlreadyExistsError
from app.schemas.classifier import FALLBACK_CATEGORY_ID, Category, CategoryId, CategoryUpdate
from app.services.category_repository import CategoryRepository

router = APIRouter(tags=["categories"])
SettingsDependency = Annotated[CatalogSettings, Depends(get_catalog_settings)]
CATEGORY_NOT_FOUND = "Categoria não encontrada"


@router.get("/categories", response_model=list[Category])
async def list_categories(settings: SettingsDependency) -> list[Category]:
    """Lista as categorias cadastradas, em ordem de ID."""

    return await CategoryRepository(settings).list_categories()


@router.post("/categories", response_model=Category, status_code=status.HTTP_201_CREATED)
async def create_category(category: Category, settings: SettingsDependency) -> Category:
    """Cadastra uma categoria que passa a ser disponibilizada pelo MCP."""

    try:
        return await CategoryRepository(settings).create_category(category)
    except CategoryAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.get("/categories/{category_id}", response_model=Category)
async def get_category(category_id: CategoryId, settings: SettingsDependency) -> Category:
    """Consulta uma categoria pelo ID."""

    category = await CategoryRepository(settings).get_category(category_id)
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=CATEGORY_NOT_FOUND)
    return category


@router.patch("/categories/{category_id}", response_model=Category)
async def update_category(
    category_id: CategoryId, update: CategoryUpdate, settings: SettingsDependency
) -> Category:
    """Atualiza o nome de uma categoria."""

    category = await CategoryRepository(settings).update_category(category_id, update.name)
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=CATEGORY_NOT_FOUND)
    return category


@router.delete("/categories/{category_id}", status_code=status.HTTP_200_OK)
async def delete_category(category_id: CategoryId, settings: SettingsDependency) -> dict[str, str]:
    """Exclui uma categoria pelo ID."""

    if category_id == FALLBACK_CATEGORY_ID:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A categoria other é usada como opção padrão da classificação",
        )
    if not await CategoryRepository(settings).delete_category(category_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=CATEGORY_NOT_FOUND)
    return {"message": "Categoria excluída com sucesso"}


@router.get("/categories/{category_id}/examples", response_model=list[str])
async def get_category_examples(category_id: CategoryId, settings: SettingsDependency) -> list[str]:
    """Lista os exemplos associados a uma categoria."""

    return await CategoryRepository(settings).get_category_examples(category_id)
