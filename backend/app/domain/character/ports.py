from typing import Protocol
from app.domain.catalog.models import CatalogSnapshot
from app.domain.character.models import (
    CharacterHistoryRecord,
    InferredCharacterProposal,
    WikipediaBiography,
)


class WikipediaExtractorPort(Protocol):
    async def fetch_biography(self, wikipedia_url: str) -> WikipediaBiography: ...


class CharacterAttributeInferencePort(Protocol):
    async def infer_character_attributes(
        self,
        biography: WikipediaBiography,
        catalog: CatalogSnapshot,
        api_key_override: str | None = None,
    ) -> InferredCharacterProposal: ...


class CharacterScriptSerializerPort(Protocol):
    def serialize_character_record(self, record: CharacterHistoryRecord) -> str: ...
