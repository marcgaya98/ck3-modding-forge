from io import BytesIO
import math
from pathlib import Path
import numpy as np
from PIL import Image
import pytest
from app.application.generate_dna_use_case import (
    DnaUseCaseDependencies,
    GeneratePersistentDnaFromImageUseCase,
)
from app.config import BACKEND_ROOT_DIRECTORY
from app.domain.catalog.models import ClausewitzImportCategory
from app.domain.dna.models import (
    CharacterSex,
    DnaGenerationCommand,
    LandmarkPoint3D,
)
from app.domain.dna.ports import DetectedFaceMesh
from app.domain.dna.symmetry import (
    IDX_CHIN_BOTTOM,
    IDX_FOREHEAD_TOP,
    IDX_LEFT_BROW,
    IDX_LEFT_CHEEK_OUTER,
    IDX_LEFT_CHEEK_SURFACE,
    IDX_LEFT_CHIN,
    IDX_LEFT_EYE_BOTTOM,
    IDX_LEFT_EYE_INNER,
    IDX_LEFT_EYE_OUTER,
    IDX_LEFT_EYE_TOP,
    IDX_LEFT_FOREHEAD,
    IDX_LEFT_JAW,
    IDX_LEFT_MOUTH,
    IDX_LEFT_NOSE_RIDGE,
    IDX_LEFT_NOSTRIL,
    IDX_LOWER_LIP_BOTTOM,
    IDX_MOUTH_CENTER_LOWER,
    IDX_MOUTH_CENTER_UPPER,
    IDX_NASION,
    IDX_NOSE_TIP,
    IDX_RIGHT_BROW,
    IDX_RIGHT_CHEEK_OUTER,
    IDX_RIGHT_CHEEK_SURFACE,
    IDX_RIGHT_CHIN,
    IDX_RIGHT_EYE_BOTTOM,
    IDX_RIGHT_EYE_INNER,
    IDX_RIGHT_EYE_OUTER,
    IDX_RIGHT_EYE_TOP,
    IDX_RIGHT_FOREHEAD,
    IDX_RIGHT_JAW,
    IDX_RIGHT_MOUTH,
    IDX_RIGHT_NOSE_RIDGE,
    IDX_RIGHT_NOSTRIL,
    IDX_SUBNASALE,
    IDX_UPPER_LIP_TOP,
    measure_facial_geometry,
)
from app.domain.errors import DomainValidationError, FaceNotDetectedError
from app.infrastructure.ai.gemini_visual_appearance import (
    HeuristicVisualAppearanceAnalyzer,
)
from app.infrastructure.catalog.clausewitz_parser import ClausewitzCatalogParser
from app.infrastructure.catalog.in_memory_catalog_repository import (
    InMemoryCatalogRepository,
)
from app.infrastructure.serializers.paradox_dna_serializer import (
    ParadoxDnaScriptSerializer,
)
from app.infrastructure.vision.mediapipe_landmark_extractor import (
    MediaPipeFacialLandmarkExtractor,
)
from app.infrastructure.vision.opencv_color_sampler import OpenCvFacialColorSampler


def _build_canonical_frontal_landmarks() -> list[LandmarkPoint3D]:
    pts = [LandmarkPoint3D(0.5, 0.5, 0.0) for _ in range(478)]
    pts[IDX_FOREHEAD_TOP] = LandmarkPoint3D(0.50, 0.20, 0.01)
    pts[IDX_CHIN_BOTTOM] = LandmarkPoint3D(0.50, 0.84, 0.00)
    pts[IDX_NASION] = LandmarkPoint3D(0.50, 0.40, -0.04)
    pts[IDX_NOSE_TIP] = LandmarkPoint3D(0.50, 0.56, -0.11)
    pts[IDX_SUBNASALE] = LandmarkPoint3D(0.50, 0.59, -0.05)
    pts[IDX_LEFT_CHEEK_OUTER] = LandmarkPoint3D(0.25, 0.52, 0.06)
    pts[IDX_RIGHT_CHEEK_OUTER] = LandmarkPoint3D(0.75, 0.52, 0.06)
    pts[IDX_LEFT_CHEEK_SURFACE] = LandmarkPoint3D(0.34, 0.53, -0.01)
    pts[IDX_RIGHT_CHEEK_SURFACE] = LandmarkPoint3D(0.66, 0.53, -0.01)
    pts[IDX_LEFT_FOREHEAD] = LandmarkPoint3D(0.28, 0.28, 0.03)
    pts[IDX_RIGHT_FOREHEAD] = LandmarkPoint3D(0.72, 0.28, 0.03)
    pts[IDX_LEFT_BROW] = LandmarkPoint3D(0.36, 0.36, -0.03)
    pts[IDX_RIGHT_BROW] = LandmarkPoint3D(0.64, 0.36, -0.03)
    pts[IDX_LEFT_EYE_OUTER] = LandmarkPoint3D(0.32, 0.41, -0.01)
    pts[IDX_LEFT_EYE_INNER] = LandmarkPoint3D(0.43, 0.41, -0.02)
    pts[IDX_RIGHT_EYE_INNER] = LandmarkPoint3D(0.57, 0.41, -0.02)
    pts[IDX_RIGHT_EYE_OUTER] = LandmarkPoint3D(0.68, 0.41, -0.01)
    pts[IDX_LEFT_EYE_TOP] = LandmarkPoint3D(0.375, 0.395, -0.02)
    pts[IDX_LEFT_EYE_BOTTOM] = LandmarkPoint3D(0.375, 0.428, -0.02)
    pts[IDX_RIGHT_EYE_TOP] = LandmarkPoint3D(0.625, 0.395, -0.02)
    pts[IDX_RIGHT_EYE_BOTTOM] = LandmarkPoint3D(0.625, 0.428, -0.02)
    pts[IDX_LEFT_NOSTRIL] = LandmarkPoint3D(0.43, 0.58, -0.04)
    pts[IDX_RIGHT_NOSTRIL] = LandmarkPoint3D(0.57, 0.58, -0.04)
    pts[IDX_LEFT_NOSE_RIDGE] = LandmarkPoint3D(0.465, 0.48, -0.05)
    pts[IDX_RIGHT_NOSE_RIDGE] = LandmarkPoint3D(0.535, 0.48, -0.05)
    pts[IDX_LEFT_MOUTH] = LandmarkPoint3D(0.39, 0.68, -0.03)
    pts[IDX_RIGHT_MOUTH] = LandmarkPoint3D(0.61, 0.68, -0.03)
    pts[IDX_UPPER_LIP_TOP] = LandmarkPoint3D(0.50, 0.655, -0.05)
    pts[IDX_MOUTH_CENTER_UPPER] = LandmarkPoint3D(0.50, 0.678, -0.04)
    pts[IDX_MOUTH_CENTER_LOWER] = LandmarkPoint3D(0.50, 0.682, -0.04)
    pts[IDX_LOWER_LIP_BOTTOM] = LandmarkPoint3D(0.50, 0.715, -0.04)
    pts[IDX_LEFT_JAW] = LandmarkPoint3D(0.28, 0.71, 0.04)
    pts[IDX_RIGHT_JAW] = LandmarkPoint3D(0.72, 0.71, 0.04)
    pts[IDX_LEFT_CHIN] = LandmarkPoint3D(0.40, 0.81, 0.01)
    pts[IDX_RIGHT_CHIN] = LandmarkPoint3D(0.60, 0.81, 0.01)
    pts[468] = LandmarkPoint3D(0.375, 0.41, -0.02)
    pts[473] = LandmarkPoint3D(0.625, 0.41, -0.02)
    return pts


def _rotate_yaw_three_quarter_view(
    points: list[LandmarkPoint3D],
    yaw_degrees: float,
) -> tuple[LandmarkPoint3D, ...]:
    yaw_rad = math.radians(yaw_degrees)
    cos_y, sin_y = math.cos(yaw_rad), math.sin(yaw_rad)
    rotated: list[LandmarkPoint3D] = []
    for pt in points:
        dx = pt.x - 0.50
        dz = pt.z
        rx = dx * cos_y - dz * sin_y
        rz = dx * sin_y + dz * cos_y
        rotated.append(LandmarkPoint3D(0.50 + rx, pt.y, rz))
    return tuple(rotated)


def _create_synthetic_portrait_png() -> bytes:
    canvas = np.zeros((240, 240, 3), dtype=np.uint8)
    canvas[:, :] = (212, 168, 140)
    canvas[0:48, :] = (65, 42, 28)
    canvas[90:108, 82:98] = (55, 110, 165)
    canvas[90:108, 142:158] = (55, 110, 165)
    buffer = BytesIO()
    Image.fromarray(canvas, mode="RGB").save(buffer, format="PNG")
    return buffer.getvalue()


def test_symmetry_correction_restores_three_quarter_portrait_proportions() -> None:
    frontal_points = tuple(_build_canonical_frontal_landmarks())
    frontal_mesh = DetectedFaceMesh(frontal_points, image_width=500, image_height=500)
    frontal_ratios, frontal_report = measure_facial_geometry(frontal_mesh, True)
    assert not frontal_report.symmetry_correction_applied

    rotated_points = _rotate_yaw_three_quarter_view(
        _build_canonical_frontal_landmarks(), yaw_degrees=24.0
    )
    rotated_mesh = DetectedFaceMesh(rotated_points, image_width=500, image_height=500)

    uncorrected_ratios, _ = measure_facial_geometry(
        rotated_mesh, enable_symmetry_correction=False
    )
    corrected_ratios, corrected_report = measure_facial_geometry(
        rotated_mesh, enable_symmetry_correction=True
    )

    assert corrected_report.symmetry_correction_applied
    assert abs(corrected_report.estimated_yaw_degrees) > 10.0
    uncorrected_error = abs(
        uncorrected_ratios.head_width_to_height - frontal_ratios.head_width_to_height
    )
    corrected_error = abs(
        corrected_ratios.head_width_to_height - frontal_ratios.head_width_to_height
    )
    assert corrected_error < uncorrected_error


async def test_dna_use_case_generates_parseable_clausewitz_dna_and_ruler_designer() -> None:
    class _StubLandmarkExtractor:
        def extract_face_mesh(self, image_bytes: bytes) -> DetectedFaceMesh:
            return DetectedFaceMesh(
                landmarks=tuple(_build_canonical_frontal_landmarks()),
                image_width=240,
                image_height=240,
            )

    repository = InMemoryCatalogRepository()
    use_case = GeneratePersistentDnaFromImageUseCase(
        DnaUseCaseDependencies(
            catalog_query=repository,
            landmark_extractor=_StubLandmarkExtractor(),
            color_sampler=OpenCvFacialColorSampler(),
            appearance_analyzer=HeuristicVisualAppearanceAnalyzer(),
            dna_serializer=ParadoxDnaScriptSerializer(),
        )
    )
    image_bytes = _create_synthetic_portrait_png()
    output = await use_case.execute(
        DnaGenerationCommand(
            image_bytes=image_bytes,
            image_mime_type="image/png",
            character_key="Maria de Montpeller",
            sex_override=CharacterSex.FEMALE,
            enable_symmetry_correction=True,
        )
    )

    assert "ruler_designer_maria_de_montpeller={" in output.scripts.ruler_designer_script
    assert "\ttype=female" in output.scripts.ruler_designer_script
    assert 'beards={ "no_beard" 0 "no_beard" 0 }' in output.scripts.ruler_designer_script
    assert output.profile.color_palette.eye.hex_preview.startswith("#")

    parser = ClausewitzCatalogParser()
    parsed_back = parser.parse_catalog_content(
        ClausewitzImportCategory.DNA_DATA,
        output.scripts.persistent_dna_script,
    )
    assert parsed_back.count_imported_items() >= 45


def test_mediapipe_extractor_rejects_invalid_bytes_and_blank_canvas() -> None:
    model_path = Path(BACKEND_ROOT_DIRECTORY) / "assets/models/face_landmarker.task"
    extractor = MediaPipeFacialLandmarkExtractor(model_asset_path=model_path)

    with pytest.raises(DomainValidationError):
        extractor.extract_face_mesh(b"not-an-image")

    blank_png = _create_synthetic_portrait_png()
    with pytest.raises(FaceNotDetectedError):
        extractor.extract_face_mesh(blank_png)
