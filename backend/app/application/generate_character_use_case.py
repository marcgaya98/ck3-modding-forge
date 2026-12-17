from dataclasses import dataclass
from app.domain.catalog.ports import CatalogQueryPort
from app.domain.character.models import (
    CharacterGenerationCommand,
    CharacterHistoryRecord,
)
from app.domain.character.ports import (
    CharacterAttributeInferencePort,
    CharacterScriptSerializerPort,
    WikipediaExtractorPort,
)
from app.domain.character.rules import (
    CharacterAssemblyContext,
    assemble_validated_character_record,
)


@dataclass(frozen=True)
class CharacterUseCaseDependencies:
    catalog_query: CatalogQueryPort
    wikipedia_extractor: WikipediaExtractorPort
    attribute_inference: CharacterAttributeInferencePort
    script_serializer: CharacterScriptSerializerPort


@dataclass(frozen=True)
class GeneratedCharacterOutput:
    record: CharacterHistoryRecord
    clausewitz_script: str
    mod_profile_id: str


class GenerateCharacterFromWikipediaUseCase:
    def __init__(self, dependencies: CharacterUseCaseDependencies) -> None:
        self._dependencies = dependencies

    async def execute(
        self,
        command: CharacterGenerationCommand,
    ) -> GeneratedCharacterOutput:
        catalog = self._dependencies.catalog_query.get_catalog_snapshot(
            command.mod_profile_id
        )
        biography = await self._dependencies.wikipedia_extractor.fetch_biography(
            command.wikipedia_url
        )
        proposal = await self._dependencies.attribute_inference.infer_character_attributes(
            biography=biography,
            catalog=catalog,
            api_key_override=command.gemini_api_key_override,
        )
        assembly = CharacterAssemblyContext(
            command=command,
            biography=biography,
            proposal=proposal,
        )
        record = assemble_validated_character_record(assembly, catalog)
        script = self._dependencies.script_serializer.serialize_character_record(record)
        return GeneratedCharacterOutput(
            record=record,
            clausewitz_script=script,
            mod_profile_id=command.mod_profile_id,
        )
