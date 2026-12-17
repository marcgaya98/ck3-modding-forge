import pytest
from app.application.catalog_use_cases import (
    ImportClausewitzCatalogUseCase,
    ImportClausewitzCommand,
    QueryCatalogUseCase,
)
from app.domain.catalog.models import (
    ClausewitzImportCategory,
    GeneCategory,
    TraitCategory,
)
from app.domain.errors import ClausewitzParseError, ResourceNotFoundError
from app.infrastructure.catalog.clausewitz_parser import ClausewitzCatalogParser
from app.infrastructure.catalog.in_memory_catalog_repository import (
    InMemoryCatalogRepository,
)


def test_parse_traits_file_with_utf8_bom_comments_and_opposites() -> None:
    sample_traits_script = """\ufeff
    # Paradox CK3 00_traits.txt sample
    @pos_compat_high = 30

    knight_errant = {
        category = fame
        martial = 3
        opposites = {
            craven
            lazy
        }
    }

    education_martial_5 = {
        category = education
        martial = 10
    }
    """
    parser = ClausewitzCatalogParser()
    batch = parser.parse_catalog_content(
        ClausewitzImportCategory.TRAITS,
        sample_traits_script,
    )

    assert len(batch.traits) == 2
    assert batch.traits[0].identifier == "knight_errant"
    assert batch.traits[0].category == TraitCategory.FAME
    assert batch.traits[0].opposites == ("craven", "lazy")
    assert batch.traits[1].category == TraitCategory.EDUCATION


def test_parse_nested_religions_and_cultures() -> None:
    parser = ClausewitzCatalogParser()
    religions_script = """
    christianity_religion = {
        hostility_override = { }
        faiths = {
            catholic = { color = { 0.8 0.8 0.6 } }
            valencian_rite = { color = { 0.9 0.5 0.2 } }
        }
    }
    """
    cultures_script = """
    balearic = {
        heritage = heritage_iberian
        language = language_catalan
    }
    """
    religion_batch = parser.parse_catalog_content(
        ClausewitzImportCategory.RELIGIONS,
        religions_script,
    )
    culture_batch = parser.parse_catalog_content(
        ClausewitzImportCategory.CULTURES,
        cultures_script,
    )

    faith_ids = [faith.identifier for faith in religion_batch.religions]
    assert faith_ids == ["catholic", "valencian_rite"]
    assert culture_batch.cultures[0].identifier == "balearic"
    assert culture_batch.cultures[0].heritage == "iberian"


def test_parse_dna_data_extracts_color_morph_and_accessory_genes() -> None:
    dna_script = """
    1000001_jaume = {
        portrait_info = {
            genes = {
                hair_color = { 45 210 45 210 }
                gene_chin_forward = { "chin_forward_pos" 155 "chin_forward_pos" 155 }
                beards = { "western_beards_straight" 128 "no_beard" 0 }
            }
        }
    }
    """
    parser = ClausewitzCatalogParser()
    dna_batch = parser.parse_catalog_content(
        ClausewitzImportCategory.DNA_DATA,
        dna_script,
    )

    genes_by_id = {gene.identifier: gene for gene in dna_batch.genes}
    assert genes_by_id["hair_color"].category == GeneCategory.COLOR
    assert genes_by_id["gene_chin_forward"].category == GeneCategory.MORPH
    assert genes_by_id["gene_chin_forward"].negative_template == "chin_forward_neg"
    assert genes_by_id["beards"].category == GeneCategory.ACCESSORY


def test_unclosed_clausewitz_block_raises_typed_parse_error() -> None:
    parser = ClausewitzCatalogParser()
    with pytest.raises(ClausewitzParseError):
        parser.parse_catalog_content(
            ClausewitzImportCategory.TRAITS,
            "broken_trait = { category = personality ",
        )


def test_catalog_repository_mod_profiles_and_import_use_case() -> None:
    repository = InMemoryCatalogRepository()
    query_use_case = QueryCatalogUseCase(repository)
    import_use_case = ImportClausewitzCatalogUseCase(
        ClausewitzCatalogParser(),
        repository,
    )

    vanilla_snapshot = query_use_case.get_snapshot("vanilla")
    rice_snapshot = query_use_case.get_snapshot("rice")

    assert vanilla_snapshot.resolve_culture_identifier("català") == "catalan"
    assert vanilla_snapshot.resolve_religion_identifier("catòlic") == "catholic"
    assert rice_snapshot.resolve_culture_identifier("sicilian") == "siculo_norman"

    import_result = import_use_case.execute(
        ImportClausewitzCommand(
            profile_id="rice",
            category=ClausewitzImportCategory.CULTURES,
            raw_script_text="menorcan = { heritage = heritage_iberian }",
        )
    )
    assert import_result.imported_count == 1
    assert import_result.updated_snapshot.resolve_culture_identifier("menorcan") == "menorcan"

    with pytest.raises(ResourceNotFoundError):
        query_use_case.get_snapshot("non_existent_mod")
