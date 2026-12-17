from dataclasses import dataclass
from app.domain.catalog.models import (
    CatalogSnapshot,
    ClausewitzImportCategory,
    ModProfile,
    ParsedClausewitzCatalogBatch,
)
from app.domain.catalog.ports import (
    CatalogMutationPort,
    CatalogQueryPort,
    ClausewitzCatalogParserPort,
)
from app.domain.errors import DomainValidationError


@dataclass(frozen=True)
class ImportClausewitzCommand:
    profile_id: str
    category: ClausewitzImportCategory
    raw_script_text: str


@dataclass(frozen=True)
class ImportClausewitzResult:
    imported_count: int
    parsed_batch: ParsedClausewitzCatalogBatch
    updated_snapshot: CatalogSnapshot


class QueryCatalogUseCase:
    def __init__(self, catalog_query: CatalogQueryPort) -> None:
        self._catalog_query = catalog_query

    def list_profiles(self) -> tuple[ModProfile, ...]:
        return self._catalog_query.list_mod_profiles()

    def get_snapshot(self, profile_id: str = "vanilla") -> CatalogSnapshot:
        return self._catalog_query.get_catalog_snapshot(profile_id)


class ImportClausewitzCatalogUseCase:
    def __init__(
        self,
        parser: ClausewitzCatalogParserPort,
        catalog_mutation: CatalogMutationPort,
    ) -> None:
        self._parser = parser
        self._catalog_mutation = catalog_mutation

    def execute(self, command: ImportClausewitzCommand) -> ImportClausewitzResult:
        parsed_batch = self._parser.parse_catalog_content(
            category=command.category,
            raw_text=command.raw_script_text,
        )
        imported_count = parsed_batch.count_imported_items()
        if imported_count == 0:
            raise DomainValidationError(
                f"No valid CK3 {command.category.value} definitions found in uploaded Clausewitz script."
            )
        updated_snapshot = self._catalog_mutation.register_imported_batch(
            profile_id=command.profile_id,
            batch=parsed_batch,
        )
        return ImportClausewitzResult(
            imported_count=imported_count,
            parsed_batch=parsed_batch,
            updated_snapshot=updated_snapshot,
        )
