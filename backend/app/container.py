from dataclasses import dataclass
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
from app.infrastructure.ai.gemini_character_inference import (
    GeminiCharacterAttributeInference,
    ResilientCharacterAttributeInference,
)
from app.infrastructure.ai.gemini_visual_appearance import (
    GeminiVisualAppearanceAnalyzer,
    HeuristicVisualAppearanceAnalyzer,
    ResilientVisualAppearanceAnalyzer,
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
from app.infrastructure.vision.mediapipe_landmark_extractor import (
    MediaPipeFacialLandmarkExtractor,
)
from app.infrastructure.vision.opencv_color_sampler import OpenCvFacialColorSampler
from app.infrastructure.wikipedia.http_wikipedia_extractor import (
    HttpWikipediaExtractor,
)


@dataclass(frozen=True)
class ServiceContainer:
    settings: ApplicationSettings
    query_catalog_use_case: QueryCatalogUseCase
    import_catalog_use_case: ImportClausewitzCatalogUseCase
    generate_character_use_case: GenerateCharacterFromWikipediaUseCase
    generate_dna_use_case: GeneratePersistentDnaFromImageUseCase


def build_service_container(
    settings: ApplicationSettings | None = None,
) -> ServiceContainer:
    resolved_settings = settings or ApplicationSettings()
    catalog_repository = InMemoryCatalogRepository()
    clausewitz_parser = ClausewitzCatalogParser()

    character_inference = ResilientCharacterAttributeInference(
        settings=resolved_settings,
        primary_gemini=GeminiCharacterAttributeInference(resolved_settings),
        fallback_heuristic=HeuristicCharacterAttributeInference(),
    )
    visual_analyzer = ResilientVisualAppearanceAnalyzer(
        settings=resolved_settings,
        primary_vision=GeminiVisualAppearanceAnalyzer(resolved_settings),
        fallback_vision=HeuristicVisualAppearanceAnalyzer(),
    )

    character_use_case = GenerateCharacterFromWikipediaUseCase(
        CharacterUseCaseDependencies(
            catalog_query=catalog_repository,
            wikipedia_extractor=HttpWikipediaExtractor(),
            attribute_inference=character_inference,
            script_serializer=ParadoxCharacterScriptSerializer(),
        )
    )
    dna_use_case = GeneratePersistentDnaFromImageUseCase(
        DnaUseCaseDependencies(
            catalog_query=catalog_repository,
            landmark_extractor=MediaPipeFacialLandmarkExtractor(
                resolved_settings.resolve_face_landmarker_path()
            ),
            color_sampler=OpenCvFacialColorSampler(),
            appearance_analyzer=visual_analyzer,
            dna_serializer=ParadoxDnaScriptSerializer(),
        )
    )
    return ServiceContainer(
        settings=resolved_settings,
        query_catalog_use_case=QueryCatalogUseCase(catalog_repository),
        import_catalog_use_case=ImportClausewitzCatalogUseCase(
            parser=clausewitz_parser,
            catalog_mutation=catalog_repository,
        ),
        generate_character_use_case=character_use_case,
        generate_dna_use_case=dna_use_case,
    )
