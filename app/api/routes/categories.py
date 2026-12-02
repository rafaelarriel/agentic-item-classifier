"""Consulta e cadastro de categorias do catálogo."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.config import CatalogSettings, get_catalog_settings
from app.core.exceptions import CategoryAlreadyExistsError
from app.schemas.classifier import Category, CategoryId
from app.services.category_repository import CategoryRepository

router = APIRouter(tags=["categories"])
SettingsDependency = Annotated[CatalogSettings, Depends(get_catalog_settings)]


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


@router.get("/categories/{category_id}/examples", response_model=list[str])
async def get_category_examples(category_id: CategoryId, settings: SettingsDependency) -> list[str]:
    """Lista os exemplos associados a uma categoria."""

    return await CategoryRepository(settings).get_category_examples(category_id)
