from dataclasses import replace
from typing import TypeVar
from app.domain.catalog.models import (
    CatalogSnapshot,
    CultureDefinition,
    GeneDefinition,
    ModProfile,
    ParsedClausewitzCatalogBatch,
    ReligionDefinition,
    TraitDefinition,
)
from app.domain.errors import ResourceNotFoundError
from app.infrastructure.catalog.vanilla_seed import (
    build_default_mod_profiles,
    build_vanilla_cultures,
    build_vanilla_genes,
    build_vanilla_religions,
    build_vanilla_traits,
)

IdentifiableItem = TypeVar(
    "IdentifiableItem",
    TraitDefinition,
    CultureDefinition,
    ReligionDefinition,
    GeneDefinition,
)


def _merge_by_identifier(
    base_items: tuple[IdentifiableItem, ...],
    extra_items: tuple[IdentifiableItem, ...],
) -> tuple[IdentifiableItem, ...]:
    merged = {item.identifier: item for item in base_items}
    for item in extra_items:
        merged[item.identifier] = item
    return tuple(merged.values())


class InMemoryCatalogRepository:
    def __init__(self) -> None:
        self._base_traits = build_vanilla_traits()
        self._base_cultures = build_vanilla_cultures()
        self._base_religions = build_vanilla_religions()
        self._base_genes = build_vanilla_genes()
        self._profiles: dict[str, ModProfile] = {
            profile.profile_id: profile for profile in build_default_mod_profiles()
        }
        self._imported_genes: dict[str, tuple[GeneDefinition, ...]] = {}

    def list_mod_profiles(self) -> tuple[ModProfile, ...]:
        return tuple(self._profiles.values())

    def get_catalog_snapshot(self, profile_id: str) -> CatalogSnapshot:
        profile = self._require_profile(profile_id)
        extra_genes = self._imported_genes.get(profile_id, ())
        return CatalogSnapshot(
            profile=profile,
            traits=_merge_by_identifier(self._base_traits, profile.extra_traits),
            cultures=_merge_by_identifier(self._base_cultures, profile.extra_cultures),
            religions=_merge_by_identifier(self._base_religions, profile.extra_religions),
            genes=_merge_by_identifier(self._base_genes, extra_genes),
        )

    def register_imported_batch(
        self,
        profile_id: str,
        batch: ParsedClausewitzCatalogBatch,
    ) -> CatalogSnapshot:
        profile = self._require_profile(profile_id)
        self._profiles[profile_id] = replace(
            profile,
            extra_traits=_merge_by_identifier(profile.extra_traits, batch.traits),
            extra_cultures=_merge_by_identifier(profile.extra_cultures, batch.cultures),
            extra_religions=_merge_by_identifier(profile.extra_religions, batch.religions),
        )
        existing_genes = self._imported_genes.get(profile_id, ())
        self._imported_genes[profile_id] = _merge_by_identifier(existing_genes, batch.genes)
        return self.get_catalog_snapshot(profile_id)

    def _require_profile(self, profile_id: str) -> ModProfile:
        profile = self._profiles.get(profile_id)
        if profile is None:
            raise ResourceNotFoundError(f"Unknown CK3 mod profile '{profile_id}'.")
        return profile
