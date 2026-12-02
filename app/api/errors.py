"""Respostas HTTP para falhas esperadas de dependências."""

from fastapi import Request
from fastapi.responses import JSONResponse


async def service_error_handler(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": str(exc)})
