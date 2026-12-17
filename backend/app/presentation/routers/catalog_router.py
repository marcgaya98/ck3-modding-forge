from typing import Annotated
from fastapi import APIRouter, Depends, File, Form, UploadFile
from app.application.catalog_use_cases import ImportClausewitzCommand
from app.container import ServiceContainer
from app.domain.catalog.models import ClausewitzImportCategory
from app.presentation.dependencies import get_service_container
from app.presentation.schemas.catalog_schemas import (
    CatalogSnapshotResponse,
    ClausewitzImportResponse,
    ModProfileDto,
    map_profile_to_dto,
    map_snapshot_to_response,
)

catalog_router = APIRouter(prefix="/api/catalog", tags=["CK3 Reference Catalog"])
ContainerDep = Annotated[ServiceContainer, Depends(get_service_container)]


@catalog_router.get("/profiles", response_model=list[ModProfileDto])
async def list_mod_profiles(container: ContainerDep) -> list[ModProfileDto]:
    profiles = container.query_catalog_use_case.list_profiles()
    return [map_profile_to_dto(profile) for profile in profiles]


@catalog_router.get(
    "/profiles/{profile_id}",
    response_model=CatalogSnapshotResponse,
)
async def get_catalog_snapshot(
    profile_id: str,
    container: ContainerDep,
) -> CatalogSnapshotResponse:
    snapshot = container.query_catalog_use_case.get_snapshot(profile_id)
    return map_snapshot_to_response(snapshot)


@catalog_router.post(
    "/profiles/{profile_id}/import",
    response_model=ClausewitzImportResponse,
)
async def import_clausewitz_file(
    profile_id: str,
    category: Annotated[ClausewitzImportCategory, Form()],
    script_file: Annotated[UploadFile, File()],
    container: ContainerDep,
) -> ClausewitzImportResponse:
    raw_bytes = await script_file.read()
    decoded_script = raw_bytes.decode("utf-8-sig", errors="replace")
    import_result = container.import_catalog_use_case.execute(
        ImportClausewitzCommand(
            profile_id=profile_id,
            category=category,
            raw_script_text=decoded_script,
        )
    )
    return ClausewitzImportResponse(
        imported_count=import_result.imported_count,
        category=category,
        snapshot=map_snapshot_to_response(import_result.updated_snapshot),
    )
