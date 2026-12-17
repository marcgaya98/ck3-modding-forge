from dataclasses import dataclass
import re
from app.domain.catalog.models import CatalogSnapshot
from app.domain.character.models import (
    BaseSkillSet,
    InferredCharacterProposal,
    WikipediaBiography,
)

GIVEN_NAME_SPLIT_PATTERN = re.compile(
    r"\s+(?:[IVXLCDM]+\b|el\s+|la\s+|the\s+|d['’]|de\s+|of\s+|von\s+)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class _DomainKeywordSignal:
    keywords: tuple[str, ...]
    attribute: str
    personality_traits: tuple[str, ...]
    secondary_traits: tuple[str, ...]


DOMAIN_SIGNALS: tuple[_DomainKeywordSignal, ...] = (
    _DomainKeywordSignal(
        keywords=("conqueridor", "conquesta", "batalla", "exèrcit", "croada", "guerra", "battle", "conquest", "war", "siege", "setge", "militar"),
        attribute="martial",
        personality_traits=("brave", "ambitious", "diligent"),
        secondary_traits=("strategist",),
    ),
    _DomainKeywordSignal(
        keywords=("tractat", "diplomàcia", "aliança", "ambaixador", "pau", "cort", "treaty", "alliance", "diplomacy", "marriage"),
        attribute="diplomacy",
        personality_traits=("gregarious", "just", "patient"),
        secondary_traits=("diplomat",),
    ),
    _DomainKeywordSignal(
        keywords=("comerç", "hisenda", "impost", "administració", "reforma", "lleis", "furs", "tax", "trade", "reform", "laws"),
        attribute="stewardship",
        personality_traits=("diligent", "just", "temperate"),
        secondary_traits=("administrator",),
    ),
    _DomainKeywordSignal(
        keywords=("conspiració", "assassinat", "espia", "intriga", "traïció", "complot", "plot", "assassination", "intrigue"),
        attribute="intrigue",
        personality_traits=("deceitful", "ambitious", "paranoid"),
        secondary_traits=("schemer",),
    ),
    _DomainKeywordSignal(
        keywords=("crònica", "filòsof", "teòleg", "universitat", "monestir", "escriptor", "llibre", "poeta", "scholar", "theology", "chronicle", "monk"),
        attribute="learning",
        personality_traits=("patient", "diligent", "humble"),
        secondary_traits=("scholar",),
    ),
    _DomainKeywordSignal(
        keywords=("pietós", "sant", "papa", "església", "catòlic", "fe", "croat", "pious", "saint", "church", "crusader"),
        attribute="learning",
        personality_traits=("zealous", "temperate", "generous"),
        secondary_traits=("pilgrim",),
    ),
)


class HeuristicCharacterAttributeInference:
    async def infer_character_attributes(
        self,
        biography: WikipediaBiography,
        catalog: CatalogSnapshot,
        api_key_override: str | None = None,
    ) -> InferredCharacterProposal:
        corpus = _build_searchable_corpus(biography)
        scores = _score_domain_signals(corpus)
        primary_attribute = max(scores, key=lambda attr: scores[attr])
        education_tier = 4 if scores[primary_attribute] >= 3 else 3
        personality_ids, secondary_ids = _collect_matching_traits(corpus)
        return InferredCharacterProposal(
            given_name=extract_historical_given_name(biography.full_title),
            is_female=biography.is_female_hint,
            culture_id=_match_catalog_culture(corpus, biography, catalog),
            religion_id=_match_catalog_religion(corpus, biography, catalog),
            education_trait_id=f"education_{primary_attribute}_{education_tier}",
            personality_trait_ids=personality_ids,
            secondary_trait_ids=secondary_ids,
            base_skills=_build_skills_from_scores(scores),
            dynasty_name_suggestion=biography.dynasty_hint,
            reasoning_notes="Deducció heurística local basada en el lèxic biogràfic i la Infobox de Viquipèdia.",
            inference_engine="heuristic_fallback",
        )


def extract_historical_given_name(full_title: str) -> str:
    without_parentheses = full_title.split("(")[0].strip()
    parts = GIVEN_NAME_SPLIT_PATTERN.split(without_parentheses, maxsplit=1)
    candidate = parts[0].strip(" ,-")
    return candidate or "Jaume"


def _build_searchable_corpus(biography: WikipediaBiography) -> str:
    infobox_values = " ".join(biography.infobox_fields.values())
    return f"{biography.full_title} {infobox_values} {biography.joined_summary()}".lower()


def _score_domain_signals(corpus: str) -> dict[str, int]:
    scores = {
        "martial": 1,
        "diplomacy": 1,
        "stewardship": 1,
        "intrigue": 0,
        "learning": 1,
    }
    for signal in DOMAIN_SIGNALS:
        hits = sum(1 for word in signal.keywords if word in corpus)
        scores[signal.attribute] += hits
    return scores


def _collect_matching_traits(corpus: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    personalities: list[str] = []
    secondaries: list[str] = []
    for signal in DOMAIN_SIGNALS:
        if any(word in corpus for word in signal.keywords):
            personalities.extend(signal.personality_traits)
            secondaries.extend(signal.secondary_traits)
    if not personalities:
        personalities.extend(("ambitious", "diligent", "brave"))
    return (tuple(personalities), tuple(secondaries))


def _build_skills_from_scores(scores: dict[str, int]) -> BaseSkillSet:
    return BaseSkillSet(
        diplomacy=min(14, 5 + scores["diplomacy"] * 2),
        martial=min(14, 5 + scores["martial"] * 2),
        stewardship=min(14, 5 + scores["stewardship"] * 2),
        intrigue=min(13, 4 + scores["intrigue"] * 2),
        learning=min(14, 5 + scores["learning"] * 2),
        prowess=min(14, 5 + scores["martial"] * 2),
    )


def _match_catalog_culture(
    corpus: str,
    biography: WikipediaBiography,
    catalog: CatalogSnapshot,
) -> str:
    if biography.culture_hint:
        direct = catalog.resolve_culture_identifier(biography.culture_hint)
        if direct is not None:
            return direct
    for culture in catalog.cultures:
        tokens = (culture.identifier, *culture.aliases)
        if any(token in corpus for token in tokens):
            return catalog.resolve_culture_identifier(culture.identifier) or culture.identifier
    return "catalan"


def _match_catalog_religion(
    corpus: str,
    biography: WikipediaBiography,
    catalog: CatalogSnapshot,
) -> str:
    if biography.religion_hint:
        direct = catalog.resolve_religion_identifier(biography.religion_hint)
        if direct is not None:
            return direct
    for religion in catalog.religions:
        tokens = (religion.identifier, *religion.aliases)
        if any(token in corpus for token in tokens):
            return catalog.resolve_religion_identifier(religion.identifier) or religion.identifier
    return "catholic"
