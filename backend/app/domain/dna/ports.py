from dataclasses import dataclass
from typing import Protocol
from app.domain.catalog.models import CatalogSnapshot
from app.domain.dna.models import (
    FacialColorPalette,
    LandmarkPoint3D,
    PersistentDnaProfile,
    VisualAppearanceSuggestion,
)


@dataclass(frozen=True)
class DetectedFaceMesh:
    landmarks: tuple[LandmarkPoint3D, ...]
    image_width: int
    image_height: int


@dataclass(frozen=True)
class SerializedDnaScripts:
    ruler_designer_script: str
    persistent_dna_script: str


class FacialLandmarkExtractorPort(Protocol):
    def extract_face_mesh(self, image_bytes: bytes) -> DetectedFaceMesh: ...


class FacialColorSamplerPort(Protocol):
    def sample_color_palette(
        self,
        image_bytes: bytes,
        face_mesh: DetectedFaceMesh,
    ) -> FacialColorPalette: ...


@dataclass(frozen=True)
class VisualAnalysisInput:
    image_bytes: bytes
    mime_type: str = "image/jpeg"
    api_key_override: str | None = None


class VisualAppearanceAnalyzerPort(Protocol):
    async def analyze_visual_appearance(
        self,
        analysis_input: VisualAnalysisInput,
        catalog: CatalogSnapshot,
    ) -> VisualAppearanceSuggestion: ...


class DnaScriptSerializerPort(Protocol):
    def serialize_dna_profile(
        self,
        profile: PersistentDnaProfile,
    ) -> SerializedDnaScripts: ...
