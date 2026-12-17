from typing import Protocol
from app.domain.catalog.models import (
    CatalogSnapshot,
    ClausewitzImportCategory,
    ModProfile,
    ParsedClausewitzCatalogBatch,
)


class CatalogQueryPort(Protocol):
    def list_mod_profiles(self) -> tuple[ModProfile, ...]: ...

    def get_catalog_snapshot(self, profile_id: str) -> CatalogSnapshot: ...


class CatalogMutationPort(Protocol):
    def register_imported_batch(
        self,
        profile_id: str,
        batch: ParsedClausewitzCatalogBatch,
    ) -> CatalogSnapshot: ...


class ClausewitzCatalogParserPort(Protocol):
    def parse_catalog_content(
        self,
        category: ClausewitzImportCategory,
        raw_text: str,
    ) -> ParsedClausewitzCatalogBatch: ...
