from dataclasses import dataclass, field
from app.domain.errors import DomainValidationError

MIN_CHARACTER_NUMERIC_ID = 1
MIN_BASE_SKILL = 0
MAX_BASE_SKILL = 20
DEFAULT_BASE_SKILL = 6
MAX_PERSONALITY_TRAITS = 4


@dataclass(frozen=True, order=True)
class HistoricalDate:
    year: int
    month: int = 1
    day: int = 1

    def __post_init__(self) -> None:
        if self.year < 1 or self.year > 9999:
            raise DomainValidationError(f"Invalid CK3 historical year: {self.year}.")
        if not (1 <= self.month <= 12):
            raise DomainValidationError(f"Invalid month: {self.month}.")
        if not (1 <= self.day <= 31):
            raise DomainValidationError(f"Invalid day: {self.day}.")

    def format_clausewitz(self) -> str:
        return f"{self.year}.{self.month}.{self.day}"


@dataclass(frozen=True)
class BaseSkillSet:
    diplomacy: int = DEFAULT_BASE_SKILL
    martial: int = DEFAULT_BASE_SKILL
    stewardship: int = DEFAULT_BASE_SKILL
    intrigue: int = DEFAULT_BASE_SKILL
    learning: int = DEFAULT_BASE_SKILL
    prowess: int = DEFAULT_BASE_SKILL

    def clamp_all(self) -> "BaseSkillSet":
        return BaseSkillSet(
            diplomacy=_clamp_skill(self.diplomacy),
            martial=_clamp_skill(self.martial),
            stewardship=_clamp_skill(self.stewardship),
            intrigue=_clamp_skill(self.intrigue),
            learning=_clamp_skill(self.learning),
            prowess=_clamp_skill(self.prowess),
        )


def _clamp_skill(raw_value: int) -> int:
    return max(MIN_BASE_SKILL, min(MAX_BASE_SKILL, raw_value))


@dataclass(frozen=True)
class WikipediaBiography:
    source_url: str
    language_code: str
    full_title: str
    summary_paragraphs: tuple[str, ...]
    infobox_fields: dict[str, str] = field(default_factory=dict)
    birth_date: HistoricalDate | None = None
    death_date: HistoricalDate | None = None
    dynasty_hint: str | None = None
    religion_hint: str | None = None
    culture_hint: str | None = None
    father_name: str | None = None
    mother_name: str | None = None
    spouse_names: tuple[str, ...] = ()
    portrait_image_url: str | None = None
    is_female_hint: bool = False

    def joined_summary(self) -> str:
        return "\n\n".join(self.summary_paragraphs)


@dataclass(frozen=True)
class InferredCharacterProposal:
    given_name: str
    is_female: bool
    culture_id: str
    religion_id: str
    education_trait_id: str
    personality_trait_ids: tuple[str, ...]
    secondary_trait_ids: tuple[str, ...] = ()
    base_skills: BaseSkillSet = field(default_factory=BaseSkillSet)
    dynasty_name_suggestion: str | None = None
    reasoning_notes: str = ""
    inference_engine: str = "gemini"


@dataclass(frozen=True)
class CharacterGenerationCommand:
    wikipedia_url: str
    character_id: int = 1000001
    dynasty_id: int | None = 10050
    mod_profile_id: str = "vanilla"
    include_base_skills: bool = True
    gemini_api_key_override: str | None = None


@dataclass(frozen=True)
class CharacterHistoryRecord:
    character_id: int
    given_name: str
    is_female: bool
    dynasty_id: int | None
    dynasty_name_comment: str | None
    religion_id: str
    culture_id: str
    education_trait_id: str
    personality_trait_ids: tuple[str, ...]
    secondary_trait_ids: tuple[str, ...]
    base_skills: BaseSkillSet | None
    birth_date: HistoricalDate
    death_date: HistoricalDate | None
    source_biography: WikipediaBiography
    inference_engine: str
    reasoning_notes: str
