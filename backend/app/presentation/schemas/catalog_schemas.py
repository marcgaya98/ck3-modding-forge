from pydantic import BaseModel
from app.domain.catalog.models import (
    CatalogSnapshot,
    ClausewitzImportCategory,
    ModProfile,
)


class ModProfileDto(BaseModel):
    profile_id: str
    display_name: str
    description: str


class CatalogItemDto(BaseModel):
    identifier: str
    display_name: str
    group: str


class CatalogSnapshotResponse(BaseModel):
    profile: ModProfileDto
    traits_count: int
    cultures_count: int
    religions_count: int
    genes_count: int
    traits: list[CatalogItemDto]
    cultures: list[CatalogItemDto]
    religions: list[CatalogItemDto]


class ClausewitzImportResponse(BaseModel):
    imported_count: int
    category: ClausewitzImportCategory
    snapshot: CatalogSnapshotResponse


def map_profile_to_dto(profile: ModProfile) -> ModProfileDto:
    return ModProfileDto(
        profile_id=profile.profile_id,
        display_name=profile.display_name,
        description=profile.description,
    )


def map_snapshot_to_response(snapshot: CatalogSnapshot) -> CatalogSnapshotResponse:
    return CatalogSnapshotResponse(
        profile=map_profile_to_dto(snapshot.profile),
        traits_count=len(snapshot.traits),
        cultures_count=len(snapshot.cultures),
        religions_count=len(snapshot.religions),
        genes_count=len(snapshot.genes),
        traits=[
            CatalogItemDto(
                identifier=item.identifier,
                display_name=item.display_name,
                group=item.category.value,
            )
            for item in snapshot.traits
        ],
        cultures=[
            CatalogItemDto(
                identifier=item.identifier,
                display_name=item.display_name,
                group=item.heritage,
            )
            for item in snapshot.cultures
        ],
        religions=[
            CatalogItemDto(
                identifier=item.identifier,
                display_name=item.display_name,
                group=item.religion_family,
            )
            for item in snapshot.religions
        ],
    )
