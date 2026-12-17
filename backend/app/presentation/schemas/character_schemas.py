from pydantic import BaseModel, Field
from app.application.generate_character_use_case import GeneratedCharacterOutput


class CharacterGenerationRequest(BaseModel):
    wikipedia_url: str = Field(min_length=10)
    character_id: int = Field(default=1000001, ge=1)
    dynasty_id: int | None = Field(default=10050, ge=1)
    mod_profile_id: str = Field(default="vanilla")
    include_base_skills: bool = Field(default=True)


class BaseSkillsDto(BaseModel):
    diplomacy: int
    martial: int
    stewardship: int
    intrigue: int
    learning: int
    prowess: int


class CharacterBiographySummaryDto(BaseModel):
    full_title: str
    source_url: str
    language_code: str
    birth_date: str
    death_date: str | None
    dynasty_hint: str | None
    father_name: str | None
    mother_name: str | None
    spouse_names: list[str]
    portrait_image_url: str | None
    excerpt: str


class CharacterGenerationResponse(BaseModel):
    character_id: int
    given_name: str
    is_female: bool
    dynasty_id: int | None
    culture_id: str
    religion_id: str
    education_trait_id: str
    personality_trait_ids: list[str]
    secondary_trait_ids: list[str]
    base_skills: BaseSkillsDto | None
    mod_profile_id: str
    inference_engine: str
    reasoning_notes: str
    clausewitz_script: str
    suggested_filename: str
    biography: CharacterBiographySummaryDto


def map_character_output_to_response(
    output: GeneratedCharacterOutput,
) -> CharacterGenerationResponse:
    record = output.record
    bio = record.source_biography
    skills_dto = (
        BaseSkillsDto(
            diplomacy=record.base_skills.diplomacy,
            martial=record.base_skills.martial,
            stewardship=record.base_skills.stewardship,
            intrigue=record.base_skills.intrigue,
            learning=record.base_skills.learning,
            prowess=record.base_skills.prowess,
        )
        if record.base_skills is not None
        else None
    )
    safe_slug = "".join(
        ch.lower() if ch.isalnum() else "_" for ch in record.given_name
    ).strip("_")
    return CharacterGenerationResponse(
        character_id=record.character_id,
        given_name=record.given_name,
        is_female=record.is_female,
        dynasty_id=record.dynasty_id,
        culture_id=record.culture_id,
        religion_id=record.religion_id,
        education_trait_id=record.education_trait_id,
        personality_trait_ids=list(record.personality_trait_ids),
        secondary_trait_ids=list(record.secondary_trait_ids),
        base_skills=skills_dto,
        mod_profile_id=output.mod_profile_id,
        inference_engine=record.inference_engine,
        reasoning_notes=record.reasoning_notes,
        clausewitz_script=output.clausewitz_script,
        suggested_filename=f"{record.character_id}_{safe_slug or 'character'}.txt",
        biography=CharacterBiographySummaryDto(
            full_title=bio.full_title,
            source_url=bio.source_url,
            language_code=bio.language_code,
            birth_date=record.birth_date.format_clausewitz(),
            death_date=(
                record.death_date.format_clausewitz()
                if record.death_date is not None
                else None
            ),
            dynasty_hint=record.dynasty_name_comment,
            father_name=bio.father_name,
            mother_name=bio.mother_name,
            spouse_names=list(bio.spouse_names),
            portrait_image_url=bio.portrait_image_url,
            excerpt=bio.summary_paragraphs[0] if bio.summary_paragraphs else "",
        ),
    )
