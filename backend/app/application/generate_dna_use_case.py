from dataclasses import dataclass
from app.domain.catalog.ports import CatalogQueryPort
from app.domain.dna.gene_translator import (
    DnaSynthesisContext,
    translate_measurements_to_dna_profile,
)
from app.domain.dna.models import DnaGenerationCommand, PersistentDnaProfile
from app.domain.dna.ports import (
    DnaScriptSerializerPort,
    FacialColorSamplerPort,
    FacialLandmarkExtractorPort,
    SerializedDnaScripts,
    VisualAnalysisInput,
    VisualAppearanceAnalyzerPort,
)
from app.domain.dna.symmetry import measure_facial_geometry


@dataclass(frozen=True)
class DnaUseCaseDependencies:
    catalog_query: CatalogQueryPort
    landmark_extractor: FacialLandmarkExtractorPort
    color_sampler: FacialColorSamplerPort
    appearance_analyzer: VisualAppearanceAnalyzerPort
    dna_serializer: DnaScriptSerializerPort


@dataclass(frozen=True)
class GeneratedDnaOutput:
    profile: PersistentDnaProfile
    scripts: SerializedDnaScripts


class GeneratePersistentDnaFromImageUseCase:
    def __init__(self, dependencies: DnaUseCaseDependencies) -> None:
        self._dependencies = dependencies

    async def execute(self, command: DnaGenerationCommand) -> GeneratedDnaOutput:
        catalog = self._dependencies.catalog_query.get_catalog_snapshot(
            command.mod_profile_id
        )
        face_mesh = self._dependencies.landmark_extractor.extract_face_mesh(
            command.image_bytes
        )
        ratios, symmetry_report = measure_facial_geometry(
            face_mesh=face_mesh,
            enable_symmetry_correction=command.enable_symmetry_correction,
        )
        color_palette = self._dependencies.color_sampler.sample_color_palette(
            image_bytes=command.image_bytes,
            face_mesh=face_mesh,
        )
        appearance = await self._dependencies.appearance_analyzer.analyze_visual_appearance(
            analysis_input=VisualAnalysisInput(
                image_bytes=command.image_bytes,
                mime_type=command.image_mime_type,
                api_key_override=command.gemini_api_key_override,
            ),
            catalog=catalog,
        )
        resolved_sex = command.sex_override or appearance.detected_sex
        synthesis = DnaSynthesisContext(
            character_key=command.character_key,
            sex=resolved_sex,
            ratios=ratios,
            symmetry_report=symmetry_report,
            color_palette=color_palette,
            appearance=appearance,
        )
        profile = translate_measurements_to_dna_profile(synthesis, catalog)
        scripts = self._dependencies.dna_serializer.serialize_dna_profile(profile)
        return GeneratedDnaOutput(profile=profile, scripts=scripts)
