"""Servidor MCP HTTP que expõe o catálogo como ferramentas para agentes."""

from mcp.server.fastmcp import FastMCP

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.services.catalog_http_client import CatalogHttpClient

settings = get_settings()
catalog = CatalogHttpClient(settings)
mcp = FastMCP(
    "Category Catalog",
    host=settings.mcp_server_host,
    port=settings.mcp_server_port,
    stateless_http=True,
)


@mcp.tool()
async def list_categories() -> list[dict[str, str]]:
    """Lista todas as categorias que podem ser usadas para classificar produtos."""

    return [category.model_dump() for category in await catalog.list_categories()]


@mcp.tool()
async def get_category(category_id: str) -> dict[str, str] | None:
    """Obtém uma categoria pelo seu identificador."""

    categories = await catalog.list_categories()
    category = next((item for item in categories if item.id == category_id), None)
    return category.model_dump() if category else None


@mcp.tool()
async def search_categories(query: str) -> list[dict[str, str]]:
    """Busca categorias por texto no identificador ou nome."""

    normalized = query.casefold().strip()
    return [
        category.model_dump()
        for category in await catalog.list_categories()
        if normalized in category.id.casefold() or normalized in category.name.casefold()
    ]


@mcp.tool()
async def get_category_examples(category_id: str) -> list[str]:
    """Retorna exemplos breves para desambiguar uma categoria conhecida."""

    return await catalog.get_category_examples(category_id)


def main() -> None:
    """Inicializa o transporte Streamable HTTP em /mcp."""

    configure_logging(settings.log_level)
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
