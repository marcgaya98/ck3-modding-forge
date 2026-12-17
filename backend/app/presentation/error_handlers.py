from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.domain.errors import (
    ClausewitzParseError,
    DomainError,
    DomainValidationError,
    ExternalServiceError,
    FaceNotDetectedError,
    ResourceNotFoundError,
)

STATUS_CODE_BY_ERROR_TYPE: dict[type[DomainError], int] = {
    DomainValidationError: 422,
    ClausewitzParseError: 422,
    FaceNotDetectedError: 422,
    ResourceNotFoundError: 404,
    ExternalServiceError: 502,
}


def register_domain_exception_handlers(application: FastAPI) -> None:
    @application.exception_handler(DomainError)
    async def handle_domain_error(
        _request: Request,
        error: DomainError,
    ) -> JSONResponse:
        status_code = STATUS_CODE_BY_ERROR_TYPE.get(type(error), 400)
        return JSONResponse(
            status_code=status_code,
            content={
                "error_code": error.error_code,
                "detail": error.message,
            },
        )
