from dataclasses import dataclass, field
from enum import StrEnum

CLAUSEWITZ_NEUTRAL_BYTE = 127


class TraitCategory(StrEnum):
    PERSONALITY = "personality"
    EDUCATION = "education"
    LIFESTYLE = "lifestyle"
    PHYSICAL = "physical"
    COMMANDER = "commander"
    FAME = "fame"


class GeneCategory(StrEnum):
    COLOR = "color"
    MORPH = "morph"
    ACCESSORY = "accessory"


class ClausewitzImportCategory(StrEnum):
    TRAITS = "traits"
    CULTURES = "cultures"
    RELIGIONS = "religions"
    DNA_DATA = "dna_data"


@dataclass(frozen=True)
class TraitDefinition:
    identifier: str
    category: TraitCategory
    display_name: str
    opposites: tuple[str, ...] = ()


@dataclass(frozen=True)
class CultureDefinition:
    identifier: str
    heritage: str
    display_name: str
    aliases: tuple[str, ...] = ()


@dataclass(frozen=True)
class ReligionDefinition:
    identifier: str
    religion_family: str
    display_name: str
    aliases: tuple[str, ...] = ()


@dataclass(frozen=True)
class GeneDefinition:
    identifier: str
    category: GeneCategory
    negative_template: str
    positive_template: str
    neutral_value: int = CLAUSEWITZ_NEUTRAL_BYTE
    available_templates: tuple[str, ...] = ()


@dataclass(frozen=True)
class ModProfile:
    profile_id: str
    display_name: str
    description: str
    culture_overrides: dict[str, str] = field(default_factory=dict)
    religion_overrides: dict[str, str] = field(default_factory=dict)
    extra_cultures: tuple[CultureDefinition, ...] = ()
    extra_religions: tuple[ReligionDefinition, ...] = ()
    extra_traits: tuple[TraitDefinition, ...] = ()


@dataclass(frozen=True)
class ParsedClausewitzCatalogBatch:
    category: ClausewitzImportCategory
    traits: tuple[TraitDefinition, ...] = ()
    cultures: tuple[CultureDefinition, ...] = ()
    religions: tuple[ReligionDefinition, ...] = ()
    genes: tuple[GeneDefinition, ...] = ()

    def count_imported_items(self) -> int:
        return (
            len(self.traits)
            + len(self.cultures)
            + len(self.religions)
            + len(self.genes)
        )


@dataclass(frozen=True)
class CatalogSnapshot:
    profile: ModProfile
    traits: tuple[TraitDefinition, ...]
    cultures: tuple[CultureDefinition, ...]
    religions: tuple[ReligionDefinition, ...]
    genes: tuple[GeneDefinition, ...]

    def list_personality_trait_ids(self) -> tuple[str, ...]:
        return tuple(
            trait.identifier
            for trait in self.traits
            if trait.category == TraitCategory.PERSONALITY
        )

    def list_education_trait_ids(self) -> tuple[str, ...]:
        return tuple(
            trait.identifier
            for trait in self.traits
            if trait.category == TraitCategory.EDUCATION
        )

    def list_secondary_trait_ids(self) -> tuple[str, ...]:
        excluded = {TraitCategory.PERSONALITY, TraitCategory.EDUCATION}
        return tuple(
            trait.identifier
            for trait in self.traits
            if trait.category not in excluded
        )

    def build_trait_index(self) -> dict[str, TraitDefinition]:
        return {trait.identifier: trait for trait in self.traits}

    def resolve_culture_identifier(self, candidate: str) -> str | None:
        normalized = candidate.strip().lower()
        if not normalized:
            return None
        mapped = self.profile.culture_overrides.get(normalized, normalized)
        return self._match_culture_token(mapped)

    def resolve_religion_identifier(self, candidate: str) -> str | None:
        normalized = candidate.strip().lower()
        if not normalized:
            return None
        mapped = self.profile.religion_overrides.get(normalized, normalized)
        return self._match_religion_token(mapped)

    def _match_culture_token(self, token: str) -> str | None:
        for culture in self.cultures:
            if culture.identifier == token or token in culture.aliases:
                return self.profile.culture_overrides.get(
                    culture.identifier, culture.identifier
                )
        return None

    def _match_religion_token(self, token: str) -> str | None:
        for religion in self.religions:
            if religion.identifier == token or token in religion.aliases:
                return self.profile.religion_overrides.get(
                    religion.identifier, religion.identifier
                )
        return None
