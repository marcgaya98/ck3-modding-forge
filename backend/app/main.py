from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.config import ApplicationSettings
from app.container import ServiceContainer, build_service_container
from app.presentation.error_handlers import register_domain_exception_handlers
from app.presentation.routers.catalog_router import catalog_router
from app.presentation.routers.character_router import character_router
from app.presentation.routers.dna_router import dna_router


class HealthCheckResponse(BaseModel):
    status: str
    gemini_configured_on_server: bool
    active_gemini_model: str
    face_landmarker_ready: bool


def create_application(
    settings: ApplicationSettings | None = None,
    container: ServiceContainer | None = None,
) -> FastAPI:
    resolved_settings = settings or ApplicationSettings()
    resolved_container = container or build_service_container(resolved_settings)

    application = FastAPI(
        title="CK3 Modding Forge API",
        description="Clean Architecture REST API for Crusader Kings III Character & Persistent DNA Generation",
        version="0.1.0",
    )
    application.state.container = resolved_container

    application.add_middleware(
        CORSMiddleware,
        allow_origins=resolved_settings.resolve_allowed_origins(),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_domain_exception_handlers(application)

    @application.get("/api/health", response_model=HealthCheckResponse, tags=["System"])
    async def check_system_health() -> HealthCheckResponse:
        model_path = resolved_container.settings.resolve_face_landmarker_path()
        return HealthCheckResponse(
            status="ok",
            gemini_configured_on_server=resolved_container.settings.has_gemini_api_key(),
            active_gemini_model=resolved_container.settings.gemini_character_model,
            face_landmarker_ready=model_path.exists(),
        )

    application.include_router(catalog_router)
    application.include_router(character_router)
    application.include_router(dna_router)
    return application


app = create_application()
