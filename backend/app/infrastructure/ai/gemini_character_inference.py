import json
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from app.config import ApplicationSettings
from app.domain.catalog.models import CatalogSnapshot
from app.domain.character.models import (
    BaseSkillSet,
    InferredCharacterProposal,
    WikipediaBiography,
)
from app.domain.character.ports import CharacterAttributeInferencePort
from app.domain.errors import ExternalServiceError


class _GeminiSkillsSchema(BaseModel):
    diplomacy: int = Field(ge=0, le=16)
    martial: int = Field(ge=0, le=16)
    stewardship: int = Field(ge=0, le=16)
    intrigue: int = Field(ge=0, le=16)
    learning: int = Field(ge=0, le=16)
    prowess: int = Field(ge=0, le=16)


class _GeminiCharacterSchema(BaseModel):
    given_name: str
    is_female: bool
    culture_id: str
    religion_id: str
    education_trait_id: str
    personality_trait_ids: list[str]
    secondary_trait_ids: list[str]
    base_skills: _GeminiSkillsSchema
    dynasty_name_suggestion: str | None = None
    reasoning_notes: str


class GeminiCharacterAttributeInference:
    def __init__(self, settings: ApplicationSettings) -> None:
        self._settings = settings

    async def infer_character_attributes(
        self,
        biography: WikipediaBiography,
        catalog: CatalogSnapshot,
        api_key_override: str | None = None,
    ) -> InferredCharacterProposal:
        active_key = (api_key_override or self._settings.gemini_api_key).strip()
        if not active_key:
            raise ExternalServiceError("Gemini API key is not configured.")
        prompt = _build_character_mapping_prompt(biography, catalog)
        parsed_payload = await self._invoke_gemini_structured(active_key, prompt)
        return _map_schema_to_proposal(parsed_payload)

    async def _invoke_gemini_structured(
        self,
        api_key: str,
        prompt: str,
    ) -> _GeminiCharacterSchema:
        client = genai.Client(api_key=api_key)
        generation_config = types.GenerateContentConfig(
            temperature=0.2,
            response_mime_type="application/json",
            response_schema=_GeminiCharacterSchema,
        )
        try:
            response = await client.aio.models.generate_content(
                model=self._settings.gemini_character_model,
                contents=prompt,
                config=generation_config,
            )
            raw_json = response.text or "{}"
            return _GeminiCharacterSchema.model_validate(json.loads(raw_json))
        except Exception as exc:
            raise ExternalServiceError(
                f"Gemini character inference failed: {exc}"
            ) from exc


def _build_character_mapping_prompt(
    biography: WikipediaBiography,
    catalog: CatalogSnapshot,
) -> str:
    personality_ids = ", ".join(catalog.list_personality_trait_ids())
    education_ids = ", ".join(catalog.list_education_trait_ids())
    secondary_ids = ", ".join(catalog.list_secondary_trait_ids())
    culture_ids = ", ".join(item.identifier for item in catalog.cultures)
    religion_ids = ", ".join(item.identifier for item in catalog.religions)
    infobox_json = json.dumps(biography.infobox_fields, ensure_ascii=False)
    return (
        "You are an expert historical modder for Crusader Kings III (Clausewitz Engine).\n"
        "Analyze the following Wikipedia biography and map the historical figure strictly "
        "to valid CK3 identifiers from the provided dictionaries.\n\n"
        f"Title: {biography.full_title}\n"
        f"Infobox: {infobox_json}\n"
        f"Biography:\n{biography.joined_summary()}\n\n"
        "Rules:\n"
        "1. given_name must be ONLY the historical first/given name without numerals or epithets (e.g. 'Jaume', not 'Jaume I el Conqueridor').\n"
        "2. Choose 1 education_trait_id strictly from ALLOWED_EDUCATIONS.\n"
        "3. Choose 3 or 4 non-opposing personality_trait_ids strictly from ALLOWED_PERSONALITIES.\n"
        "4. Choose 0 to 2 secondary_trait_ids strictly from ALLOWED_SECONDARY_TRAITS.\n"
        "5. Choose culture_id from ALLOWED_CULTURES and religion_id from ALLOWED_RELIGIONS.\n"
        "6. Write reasoning_notes concisely in Catalan explaining the historical justification.\n\n"
        f"ALLOWED_EDUCATIONS: [{education_ids}]\n"
        f"ALLOWED_PERSONALITIES: [{personality_ids}]\n"
        f"ALLOWED_SECONDARY_TRAITS: [{secondary_ids}]\n"
        f"ALLOWED_CULTURES: [{culture_ids}]\n"
        f"ALLOWED_RELIGIONS: [{religion_ids}]\n"
    )


def _map_schema_to_proposal(schema: _GeminiCharacterSchema) -> InferredCharacterProposal:
    return InferredCharacterProposal(
        given_name=schema.given_name,
        is_female=schema.is_female,
        culture_id=schema.culture_id,
        religion_id=schema.religion_id,
        education_trait_id=schema.education_trait_id,
        personality_trait_ids=tuple(schema.personality_trait_ids),
        secondary_trait_ids=tuple(schema.secondary_trait_ids),
        base_skills=BaseSkillSet(
            diplomacy=schema.base_skills.diplomacy,
            martial=schema.base_skills.martial,
            stewardship=schema.base_skills.stewardship,
            intrigue=schema.base_skills.intrigue,
            learning=schema.base_skills.learning,
            prowess=schema.base_skills.prowess,
        ),
        dynasty_name_suggestion=schema.dynasty_name_suggestion,
        reasoning_notes=schema.reasoning_notes,
        inference_engine="gemini",
    )


class ResilientCharacterAttributeInference:
    def __init__(
        self,
        settings: ApplicationSettings,
        primary_gemini: CharacterAttributeInferencePort,
        fallback_heuristic: CharacterAttributeInferencePort,
    ) -> None:
        self._settings = settings
        self._primary_gemini = primary_gemini
        self._fallback_heuristic = fallback_heuristic

    async def infer_character_attributes(
        self,
        biography: WikipediaBiography,
        catalog: CatalogSnapshot,
        api_key_override: str | None = None,
    ) -> InferredCharacterProposal:
        has_override = bool(api_key_override and api_key_override.strip())
        if has_override or self._settings.has_gemini_api_key():
            return await self._primary_gemini.infer_character_attributes(
                biography=biography,
                catalog=catalog,
                api_key_override=api_key_override,
            )
        return await self._fallback_heuristic.infer_character_attributes(
            biography=biography,
            catalog=catalog,
        )
