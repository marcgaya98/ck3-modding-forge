from dataclasses import dataclass
from app.domain.catalog.models import CatalogSnapshot, TraitCategory, TraitDefinition
from app.domain.character.models import (
    CharacterGenerationCommand,
    CharacterHistoryRecord,
    HistoricalDate,
    InferredCharacterProposal,
    MAX_PERSONALITY_TRAITS,
    MIN_CHARACTER_NUMERIC_ID,
    WikipediaBiography,
)
from app.domain.errors import DomainValidationError

DEFAULT_FALLBACK_CULTURE = "catalan"
DEFAULT_FALLBACK_RELIGION = "catholic"
DEFAULT_FALLBACK_EDUCATION = "education_diplomacy_3"
DEFAULT_BIRTH_YEAR = 1066
APPROXIMATE_LIFESPAN_YEARS = 55
MAX_SECONDARY_TRAITS = 3


@dataclass(frozen=True)
class CharacterAssemblyContext:
    command: CharacterGenerationCommand
    biography: WikipediaBiography
    proposal: InferredCharacterProposal


def assemble_validated_character_record(
    assembly: CharacterAssemblyContext,
    catalog: CatalogSnapshot,
) -> CharacterHistoryRecord:
    _validate_numeric_identifiers(assembly.command)
    trait_index = catalog.build_trait_index()
    personality_ids = _select_personality_traits(
        assembly.proposal.personality_trait_ids,
        trait_index,
    )
    secondary_ids = _select_secondary_traits(
        assembly.proposal.secondary_trait_ids,
        set(personality_ids),
        trait_index,
    )
    birth_date, death_date = _resolve_chronology(assembly.biography)
    return CharacterHistoryRecord(
        character_id=assembly.command.character_id,
        given_name=_sanitize_character_name(
            assembly.proposal.given_name,
            assembly.biography.full_title,
        ),
        is_female=assembly.proposal.is_female,
        dynasty_id=assembly.command.dynasty_id,
        dynasty_name_comment=(
            assembly.proposal.dynasty_name_suggestion or assembly.biography.dynasty_hint
        ),
        religion_id=_resolve_valid_religion(
            assembly.proposal.religion_id,
            assembly.biography,
            catalog,
        ),
        culture_id=_resolve_valid_culture(
            assembly.proposal.culture_id,
            assembly.biography,
            catalog,
        ),
        education_trait_id=_resolve_valid_education(
            assembly.proposal.education_trait_id,
            trait_index,
        ),
        personality_trait_ids=personality_ids,
        secondary_trait_ids=secondary_ids,
        base_skills=(
            assembly.proposal.base_skills.clamp_all()
            if assembly.command.include_base_skills
            else None
        ),
        birth_date=birth_date,
        death_date=death_date,
        source_biography=assembly.biography,
        inference_engine=assembly.proposal.inference_engine,
        reasoning_notes=assembly.proposal.reasoning_notes,
    )


def _validate_numeric_identifiers(command: CharacterGenerationCommand) -> None:
    if command.character_id < MIN_CHARACTER_NUMERIC_ID:
        raise DomainValidationError("Character ID must be a positive integer (>= 1).")
    if command.dynasty_id is not None and command.dynasty_id < MIN_CHARACTER_NUMERIC_ID:
        raise DomainValidationError("Dynasty ID must be a positive integer (>= 1).")


def _sanitize_character_name(proposed_name: str, fallback_title: str) -> str:
    cleaned = proposed_name.strip().replace('"', "")
    if cleaned:
        return cleaned
    return fallback_title.split("(")[0].strip().replace('"', "") or "Unknown"


def _resolve_valid_culture(
    proposed_culture: str,
    biography: WikipediaBiography,
    catalog: CatalogSnapshot,
) -> str:
    for candidate in (proposed_culture, biography.culture_hint or ""):
        resolved = catalog.resolve_culture_identifier(candidate)
        if resolved is not None:
            return resolved
    return (
        catalog.resolve_culture_identifier(DEFAULT_FALLBACK_CULTURE)
        or DEFAULT_FALLBACK_CULTURE
    )


def _resolve_valid_religion(
    proposed_religion: str,
    biography: WikipediaBiography,
    catalog: CatalogSnapshot,
) -> str:
    for candidate in (proposed_religion, biography.religion_hint or ""):
        resolved = catalog.resolve_religion_identifier(candidate)
        if resolved is not None:
            return resolved
    return (
        catalog.resolve_religion_identifier(DEFAULT_FALLBACK_RELIGION)
        or DEFAULT_FALLBACK_RELIGION
    )


def _resolve_valid_education(
    proposed_education: str,
    trait_index: dict[str, TraitDefinition],
) -> str:
    trait = trait_index.get(proposed_education.strip().lower())
    if trait is not None and trait.category == TraitCategory.EDUCATION:
        return trait.identifier
    return DEFAULT_FALLBACK_EDUCATION


def _select_personality_traits(
    candidates: tuple[str, ...],
    trait_index: dict[str, TraitDefinition],
) -> tuple[str, ...]:
    accepted: list[str] = []
    forbidden: set[str] = set()
    for raw_id in candidates:
        normalized = raw_id.strip().lower()
        trait = trait_index.get(normalized)
        if trait is None or trait.category != TraitCategory.PERSONALITY:
            continue
        if normalized in accepted or normalized in forbidden:
            continue
        accepted.append(normalized)
        forbidden.update(trait.opposites)
        if len(accepted) >= MAX_PERSONALITY_TRAITS:
            break
    return tuple(accepted)


def _select_secondary_traits(
    candidates: tuple[str, ...],
    already_selected: set[str],
    trait_index: dict[str, TraitDefinition],
) -> tuple[str, ...]:
    excluded_categories = {TraitCategory.PERSONALITY, TraitCategory.EDUCATION}
    accepted: list[str] = []
    if "historical_character" in trait_index:
        accepted.append("historical_character")
    for raw_id in candidates:
        normalized = raw_id.strip().lower()
        trait = trait_index.get(normalized)
        if trait is None or trait.category in excluded_categories:
            continue
        if normalized not in accepted and normalized not in already_selected:
            accepted.append(normalized)
    return tuple(accepted[:MAX_SECONDARY_TRAITS])


def _resolve_chronology(
    biography: WikipediaBiography,
) -> tuple[HistoricalDate, HistoricalDate | None]:
    birth = biography.birth_date
    death = biography.death_date
    if birth is not None and death is not None:
        return (birth, None) if death < birth else (birth, death)
    if birth is not None:
        return (birth, None)
    if death is not None:
        estimated_birth_year = max(1, death.year - APPROXIMATE_LIFESPAN_YEARS)
        return (HistoricalDate(year=estimated_birth_year, month=1, day=1), death)
    return (HistoricalDate(year=DEFAULT_BIRTH_YEAR, month=1, day=1), None)
