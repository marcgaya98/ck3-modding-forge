from app.application.generate_character_use_case import (
    CharacterUseCaseDependencies,
    GenerateCharacterFromWikipediaUseCase,
)
from app.domain.character.models import (
    BaseSkillSet,
    CharacterGenerationCommand,
    HistoricalDate,
    InferredCharacterProposal,
    WikipediaBiography,
)
from app.domain.character.rules import (
    CharacterAssemblyContext,
    assemble_validated_character_record,
)
from app.infrastructure.ai.heuristic_character_inference import (
    HeuristicCharacterAttributeInference,
)
from app.infrastructure.catalog.in_memory_catalog_repository import (
    InMemoryCatalogRepository,
)
from app.infrastructure.serializers.paradox_character_serializer import (
    ParadoxCharacterScriptSerializer,
)


class _StubWikipediaExtractor:
    def __init__(self, biography: WikipediaBiography) -> None:
        self._biography = biography

    async def fetch_biography(self, wikipedia_url: str) -> WikipediaBiography:
        return self._biography


def _build_jaume_biography() -> WikipediaBiography:
    return WikipediaBiography(
        source_url="https://ca.wikipedia.org/wiki/Jaume_I_el_Conqueridor",
        language_code="ca",
        full_title="Jaume I el Conqueridor",
        summary_paragraphs=(
            "Jaume I el Conqueridor fou rei d'Aragó, de València i comte de Barcelona.",
            "Liderà la conquesta militar de Mallorca i València amb batalles, setges i els Furs.",
        ),
        infobox_fields={"dinastia": "Casal de Barcelona", "religió": "Catolicisme"},
        birth_date=HistoricalDate(1208, 2, 2),
        death_date=HistoricalDate(1276, 7, 27),
        dynasty_hint="Casal de Barcelona",
        religion_hint="Catolicisme",
        culture_hint="Corona d'Aragó, Catalunya",
        father_name="Pere el Catòlic",
        mother_name="Maria de Montpeller",
    )


def test_domain_rules_remove_opposing_traits_and_enforce_limits() -> None:
    repository = InMemoryCatalogRepository()
    catalog = repository.get_catalog_snapshot("vanilla")
    biography = _build_jaume_biography()
    proposal = InferredCharacterProposal(
        given_name="Jaume",
        is_female=False,
        culture_id="catalan",
        religion_id="catholic",
        education_trait_id="education_martial_4",
        personality_trait_ids=(
            "brave",
            "craven",
            "ambitious",
            "content",
            "diligent",
            "just",
            "patient",
        ),
        secondary_trait_ids=("strategist",),
        base_skills=BaseSkillSet(martial=25, diplomacy=-2),
    )
    command = CharacterGenerationCommand(
        wikipedia_url=biography.source_url,
        character_id=1000001,
        dynasty_id=10050,
    )
    record = assemble_validated_character_record(
        CharacterAssemblyContext(command=command, biography=biography, proposal=proposal),
        catalog,
    )

    assert record.personality_trait_ids == ("brave", "ambitious", "diligent", "just")
    assert "craven" not in record.personality_trait_ids
    assert "content" not in record.personality_trait_ids
    assert record.base_skills is not None
    assert record.base_skills.martial == 20
    assert record.base_skills.diplomacy == 0


async def test_generate_character_use_case_outputs_exact_paradox_syntax() -> None:
    repository = InMemoryCatalogRepository()
    biography = _build_jaume_biography()
    use_case = GenerateCharacterFromWikipediaUseCase(
        CharacterUseCaseDependencies(
            catalog_query=repository,
            wikipedia_extractor=_StubWikipediaExtractor(biography),
            attribute_inference=HeuristicCharacterAttributeInference(),
            script_serializer=ParadoxCharacterScriptSerializer(),
        )
    )
    output = await use_case.execute(
        CharacterGenerationCommand(
            wikipedia_url=biography.source_url,
            character_id=1000001,
            dynasty_id=10050,
            mod_profile_id="historical_figure",
        )
    )

    script = output.clausewitz_script
    assert "1000001 = {" in script
    assert '\tname = "Jaume"' in script
    assert "\tdynasty = 10050" in script
    assert '\treligion = "catholic"' in script
    assert '\tculture = "catalan"' in script
    assert "\ttrait = education_martial_" in script
    assert "\ttrait = brave" in script
    assert "\ttrait = ambitious" in script
    assert "\ttrait = historical_character" in script
    assert "\t1208.2.2 = {\n\t\tbirth = yes\n\t}" in script
    assert "\t1276.7.27 = {\n\t\tdeath = yes\n\t}" in script
