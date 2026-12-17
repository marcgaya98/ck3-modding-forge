from fastapi import Request
from app.container import ServiceContainer


def get_service_container(request: Request) -> ServiceContainer:
    container: ServiceContainer = request.app.state.container
    return container
