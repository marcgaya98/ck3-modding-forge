from dataclasses import dataclass
import json
import cv2
from google import genai
from google.genai import types
import numpy as np
from pydantic import BaseModel, Field
from app.config import ApplicationSettings
from app.domain.catalog.models import CatalogSnapshot
from app.domain.dna.models import (
    CharacterSex,
    VisualAppearanceSuggestion,
    clamp_gene_byte,
)
from app.domain.dna.ports import (
    VisualAnalysisInput,
    VisualAppearanceAnalyzerPort,
)
from app.domain.errors import ExternalServiceError
from app.infrastructure.vision.mediapipe_landmark_extractor import decode_rgb_image_bytes


@dataclass(frozen=True)
class ImagePayload:
    raw_bytes: bytes
    mime_type: str


class _GeminiAppearanceSchema(BaseModel):
    detected_sex: str
    hairstyle_template: str
    hairstyle_index_byte: int = Field(ge=0, le=255)
    beard_template: str
    beard_index_byte: int = Field(ge=0, le=255)
    complexion_template: str
    complexion_intensity_byte: int = Field(ge=0, le=255)
    age_template: str
    age_intensity_byte: int = Field(ge=0, le=255)
    eyebrow_shape_template: str
    eyebrow_fullness_template: str
    visual_notes: str


class HeuristicVisualAppearanceAnalyzer:
    async def analyze_visual_appearance(
        self,
        analysis_input: VisualAnalysisInput,
        catalog: CatalogSnapshot,
    ) -> VisualAppearanceSuggestion:
        rgb_matrix = decode_rgb_image_bytes(analysis_input.image_bytes)
        gray_matrix = cv2.cvtColor(rgb_matrix, cv2.COLOR_RGB2GRAY)
        wrinkle_score = _estimate_texture_roughness(gray_matrix)
        has_dark_lower_jaw = _detect_jaw_beard_contrast(gray_matrix)
        beard_template = "western_beards_straight" if has_dark_lower_jaw else "no_beard"
        complexion_idx = min(5, max(1, 1 + int(wrinkle_score // 45)))
        return VisualAppearanceSuggestion(
            detected_sex=CharacterSex.MALE,
            hairstyle_template="western_hairstyles_wavy",
            hairstyle_index_byte=128,
            beard_template=beard_template,
            beard_index_byte=140 if has_dark_lower_jaw else 0,
            complexion_template=f"complexion_{complexion_idx}",
            complexion_intensity_byte=clamp_gene_byte(85 + wrinkle_score * 0.7),
            age_template="old_2" if wrinkle_score > 110 else "old_1",
            age_intensity_byte=clamp_gene_byte(60 + wrinkle_score * 0.9),
            eyebrow_shape_template="avg_spacing_avg_thickness",
            eyebrow_fullness_template="layer_2_avg_thickness",
            analysis_engine="opencv_heuristic_fallback",
            visual_notes="Estimació visual local de textura cutània, edat aparent i contrast de barba.",
        )


def _estimate_texture_roughness(gray_matrix: np.ndarray) -> float:
    height, width = gray_matrix.shape
    central_crop = gray_matrix[
        int(height * 0.25) : int(height * 0.70),
        int(width * 0.25) : int(width * 0.75),
    ]
    if central_crop.size == 0:
        return 60.0
    laplacian_var = float(cv2.Laplacian(central_crop, cv2.CV_64F).var())
    return min(180.0, max(20.0, laplacian_var * 0.15))


def _detect_jaw_beard_contrast(gray_matrix: np.ndarray) -> bool:
    height, width = gray_matrix.shape
    cheek_band = gray_matrix[
        int(height * 0.42) : int(height * 0.56),
        int(width * 0.30) : int(width * 0.70),
    ]
    chin_band = gray_matrix[
        int(height * 0.68) : int(height * 0.85),
        int(width * 0.32) : int(width * 0.68),
    ]
    if cheek_band.size == 0 or chin_band.size == 0:
        return False
    cheek_luma = float(np.median(cheek_band))
    chin_luma = float(np.median(chin_band))
    return (cheek_luma - chin_luma) > 26.0


class GeminiVisualAppearanceAnalyzer:
    def __init__(self, settings: ApplicationSettings) -> None:
        self._settings = settings

    async def analyze_visual_appearance(
        self,
        analysis_input: VisualAnalysisInput,
        catalog: CatalogSnapshot,
    ) -> VisualAppearanceSuggestion:
        active_key = (
            analysis_input.api_key_override or self._settings.gemini_api_key
        ).strip()
        if not active_key:
            raise ExternalServiceError("Gemini API key is not configured.")
        image_payload = ImagePayload(
            raw_bytes=analysis_input.image_bytes,
            mime_type=analysis_input.mime_type,
        )
        prompt = _build_vision_prompt(catalog)
        schema = await self._invoke_gemini_vision(active_key, image_payload, prompt)
        return _map_vision_schema(schema)

    async def _invoke_gemini_vision(
        self,
        api_key: str,
        image_payload: ImagePayload,
        prompt: str,
    ) -> _GeminiAppearanceSchema:
        client = genai.Client(api_key=api_key)
        image_part = types.Part.from_bytes(
            data=image_payload.raw_bytes,
            mime_type=image_payload.mime_type,
        )
        config = types.GenerateContentConfig(
            temperature=0.15,
            response_mime_type="application/json",
            response_schema=_GeminiAppearanceSchema,
        )
        try:
            response = await client.aio.models.generate_content(
                model=self._settings.gemini_vision_model,
                contents=[image_part, prompt],
                config=config,
            )
            return _GeminiAppearanceSchema.model_validate(
                json.loads(response.text or "{}")
            )
        except Exception as exc:
            raise ExternalServiceError(
                f"Gemini Vision portrait analysis failed: {exc}"
            ) from exc


def _build_vision_prompt(catalog: CatalogSnapshot) -> str:
    templates_by_gene = {
        gene.identifier: ", ".join(gene.available_templates)
        for gene in catalog.genes
        if gene.available_templates
    }
    return (
        "Analyze this portrait/photo for Crusader Kings III Persistent DNA generation.\n"
        "Select the closest matching templates strictly from the allowed CK3 lists:\n"
        f"- detected_sex: 'male' or 'female'\n"
        f"- hairstyle_template: [{templates_by_gene.get('hairstyles', 'western_hairstyles_straight')}]\n"
        f"- beard_template: [{templates_by_gene.get('beards', 'no_beard')}] (must be 'no_beard' if female or clean-shaven)\n"
        f"- complexion_template: [{templates_by_gene.get('complexion', 'complexion_1')}]\n"
        f"- age_template: [{templates_by_gene.get('gene_age', 'old_1')}]\n"
        f"- eyebrow_shape_template: [{templates_by_gene.get('gene_eyebrows_shape', 'avg_spacing_avg_thickness')}]\n"
        f"- eyebrow_fullness_template: [{templates_by_gene.get('gene_eyebrows_fullness', 'layer_2_avg_thickness')}]\n"
        "Provide index/intensity bytes (0-255) and brief visual_notes in Catalan."
    )


def _map_vision_schema(schema: _GeminiAppearanceSchema) -> VisualAppearanceSuggestion:
    sex = (
        CharacterSex.FEMALE
        if schema.detected_sex.strip().lower() == "female"
        else CharacterSex.MALE
    )
    return VisualAppearanceSuggestion(
        detected_sex=sex,
        hairstyle_template=schema.hairstyle_template,
        hairstyle_index_byte=schema.hairstyle_index_byte,
        beard_template="no_beard" if sex == CharacterSex.FEMALE else schema.beard_template,
        beard_index_byte=0 if sex == CharacterSex.FEMALE else schema.beard_index_byte,
        complexion_template=schema.complexion_template,
        complexion_intensity_byte=schema.complexion_intensity_byte,
        age_template=schema.age_template,
        age_intensity_byte=schema.age_intensity_byte,
        eyebrow_shape_template=schema.eyebrow_shape_template,
        eyebrow_fullness_template=schema.eyebrow_fullness_template,
        analysis_engine="gemini_vision",
        visual_notes=schema.visual_notes,
    )


class ResilientVisualAppearanceAnalyzer:
    def __init__(
        self,
        settings: ApplicationSettings,
        primary_vision: VisualAppearanceAnalyzerPort,
        fallback_vision: VisualAppearanceAnalyzerPort,
    ) -> None:
        self._settings = settings
        self._primary_vision = primary_vision
        self._fallback_vision = fallback_vision

    async def analyze_visual_appearance(
        self,
        analysis_input: VisualAnalysisInput,
        catalog: CatalogSnapshot,
    ) -> VisualAppearanceSuggestion:
        has_override = bool(
            analysis_input.api_key_override and analysis_input.api_key_override.strip()
        )
        if has_override or self._settings.has_gemini_api_key():
            return await self._primary_vision.analyze_visual_appearance(
                analysis_input=analysis_input,
                catalog=catalog,
            )
        return await self._fallback_vision.analyze_visual_appearance(
            analysis_input=analysis_input,
            catalog=catalog,
        )
