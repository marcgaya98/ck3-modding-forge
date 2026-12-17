from io import BytesIO
import httpx
import numpy as np
from PIL import Image
from app.application.catalog_use_cases import (
    ImportClausewitzCatalogUseCase,
    QueryCatalogUseCase,
)
from app.application.generate_character_use_case import (
    CharacterUseCaseDependencies,
    GenerateCharacterFromWikipediaUseCase,
)
from app.application.generate_dna_use_case import (
    DnaUseCaseDependencies,
    GeneratePersistentDnaFromImageUseCase,
)
from app.config import ApplicationSettings
from app.container import ServiceContainer
from app.domain.character.models import HistoricalDate, WikipediaBiography
from app.domain.dna.ports import DetectedFaceMesh
from app.infrastructure.ai.gemini_visual_appearance import (
    HeuristicVisualAppearanceAnalyzer,
)
from app.infrastructure.ai.heuristic_character_inference import (
    HeuristicCharacterAttributeInference,
)
from app.infrastructure.catalog.clausewitz_parser import ClausewitzCatalogParser
from app.infrastructure.catalog.in_memory_catalog_repository import (
    InMemoryCatalogRepository,
)
from app.infrastructure.serializers.paradox_character_serializer import (
    ParadoxCharacterScriptSerializer,
)
from app.infrastructure.serializers.paradox_dna_serializer import (
    ParadoxDnaScriptSerializer,
)
from app.infrastructure.vision.opencv_color_sampler import OpenCvFacialColorSampler
from app.main import create_application
from tests.unit.test_symmetry_and_gene_translator import (
    _build_canonical_frontal_landmarks,
)


class _StubWikiExtractor:
    async def fetch_biography(self, wikipedia_url: str) -> WikipediaBiography:
        return WikipediaBiography(
            source_url=wikipedia_url,
            language_code="ca",
            full_title="Jaume I el Conqueridor",
            summary_paragraphs=(
                "Jaume I el Conqueridor fou rei d'Aragó i de València, cèlebre per les seues conquestes militars i els Furs.",
            ),
            birth_date=HistoricalDate(1208, 2, 2),
            death_date=HistoricalDate(1276, 7, 27),
            dynasty_hint="Casal de Barcelona",
            religion_hint="Catolicisme",
            culture_hint="Català",
        )


class _StubFaceExtractor:
    def extract_face_mesh(self, image_bytes: bytes) -> DetectedFaceMesh:
        return DetectedFaceMesh(
            landmarks=tuple(_build_canonical_frontal_landmarks()),
            image_width=200,
            image_height=200,
        )


def _create_test_app():
    settings = ApplicationSettings(gemini_api_key="")
    repo = InMemoryCatalogRepository()
    parser = ClausewitzCatalogParser()
    container = ServiceContainer(
        settings=settings,
        query_catalog_use_case=QueryCatalogUseCase(repo),
        import_catalog_use_case=ImportClausewitzCatalogUseCase(parser, repo),
        generate_character_use_case=GenerateCharacterFromWikipediaUseCase(
            CharacterUseCaseDependencies(
                catalog_query=repo,
                wikipedia_extractor=_StubWikiExtractor(),
                attribute_inference=HeuristicCharacterAttributeInference(),
                script_serializer=ParadoxCharacterScriptSerializer(),
            )
        ),
        generate_dna_use_case=GeneratePersistentDnaFromImageUseCase(
            DnaUseCaseDependencies(
                catalog_query=repo,
                landmark_extractor=_StubFaceExtractor(),
                color_sampler=OpenCvFacialColorSampler(),
                appearance_analyzer=HeuristicVisualAppearanceAnalyzer(),
                dna_serializer=ParadoxDnaScriptSerializer(),
            )
        ),
    )
    return create_application(settings=settings, container=container)


def _build_png_bytes() -> bytes:
    arr = np.full((200, 200, 3), (205, 165, 138), dtype=np.uint8)
    buf = BytesIO()
    Image.fromarray(arr, mode="RGB").save(buf, format="PNG")
    return buf.getvalue()


async def test_health_and_catalog_endpoints() -> None:
    test_app = _create_test_app()
    transport = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        health = await client.get("/api/health")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"

        profiles = await client.get("/api/catalog/profiles")
        assert profiles.status_code == 200
        profile_ids = [item["profile_id"] for item in profiles.json()]
        assert "vanilla" in profile_ids
        assert "rice" in profile_ids
        assert "historical_figure" in profile_ids

        missing = await client.get("/api/catalog/profiles/unknown_mod")
        assert missing.status_code == 404
        assert missing.json()["error_code"] == "RESOURCE_NOT_FOUND"


async def test_clausewitz_file_upload_import_endpoint() -> None:
    test_app = _create_test_app()
    transport = httpx.ASGITransport(app=test_app)
    clausewitz_content = b"ausias_poet = { category = lifestyle learning = 3 }"
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        upload_response = await client.post(
            "/api/catalog/profiles/vanilla/import",
            data={"category": "traits"},
            files={"script_file": ("custom_traits.txt", clausewitz_content, "text/plain")},
        )
    assert upload_response.status_code == 200
    body = upload_response.json()
    assert body["imported_count"] == 1
    trait_ids = [item["identifier"] for item in body["snapshot"]["traits"]]
    assert "ausias_poet" in trait_ids


async def test_character_and_dna_generation_endpoints() -> None:
    test_app = _create_test_app()
    transport = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        char_response = await client.post(
            "/api/characters/generate",
            json={
                "wikipedia_url": "https://ca.wikipedia.org/wiki/Jaume_I_el_Conqueridor",
                "character_id": 1000001,
                "dynasty_id": 10050,
                "mod_profile_id": "vanilla",
            },
        )
        assert char_response.status_code == 200
        char_payload = char_response.json()
        assert char_payload["given_name"] == "Jaume"
        assert "1000001 = {" in char_payload["clausewitz_script"]
        assert char_payload["suggested_filename"] == "1000001_jaume.txt"

        dna_response = await client.post(
            "/api/dna/generate",
            data={
                "character_key": "jaume_i",
                "sex_override": "male",
                "enable_symmetry_correction": "true",
                "mod_profile_id": "vanilla",
            },
            files={"portrait_file": ("portrait.png", _build_png_bytes(), "image/png")},
        )
        assert dna_response.status_code == 200
        dna_payload = dna_response.json()
        assert "ruler_designer_jaume_i={" in dna_payload["ruler_designer_script"]
        assert "jaume_i_dna = {" in dna_payload["persistent_dna_script"]
        assert len(dna_payload["top_gene_deviations"]) > 0
