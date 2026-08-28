from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class HirePeekError(Exception):
    status_code = 500

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class UnsupportedFormatError(HirePeekError):
    status_code = 415


class DocumentParseError(HirePeekError):
    status_code = 422


class FileTooLargeError(HirePeekError):
    status_code = 413


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(HirePeekError)
    async def _handle(_: Request, exc: HirePeekError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"message": exc.message, "error": type(exc).__name__},
        )
