class DomainError(Exception):
    """Base typed exception for all domain-level failures."""

    def __init__(self, message: str, error_code: str = "DOMAIN_ERROR") -> None:
        super().__init__(message)
        self.message = message
        self.error_code = error_code


class DomainValidationError(DomainError):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, error_code="VALIDATION_ERROR")


class ResourceNotFoundError(DomainError):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, error_code="RESOURCE_NOT_FOUND")


class ClausewitzParseError(DomainError):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, error_code="CLAUSEWITZ_PARSE_ERROR")


class ExternalServiceError(DomainError):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, error_code="EXTERNAL_SERVICE_ERROR")


class FaceNotDetectedError(DomainError):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, error_code="FACE_NOT_DETECTED")
