from dataclasses import dataclass
from enum import StrEnum

CLAUSEWITZ_MIN_GENE_BYTE = 0
CLAUSEWITZ_NEUTRAL_GENE_BYTE = 127
CLAUSEWITZ_MAX_GENE_BYTE = 255
CANONICAL_FACE_MESH_MIN_POINTS = 468


def clamp_gene_byte(raw_value: int | float) -> int:
    rounded = int(round(raw_value))
    return max(CLAUSEWITZ_MIN_GENE_BYTE, min(CLAUSEWITZ_MAX_GENE_BYTE, rounded))


class CharacterSex(StrEnum):
    MALE = "male"
    FEMALE = "female"


@dataclass(frozen=True)
class LandmarkPoint3D:
    x: float
    y: float
    z: float


@dataclass(frozen=True)
class SymmetryAnalysisReport:
    estimated_yaw_degrees: float
    estimated_roll_degrees: float
    bilateral_asymmetry_ratio: float
    symmetry_correction_applied: bool


@dataclass(frozen=True)
class FacialGeometryRatios:
    head_width_to_height: float
    forehead_height_ratio: float
    forehead_width_ratio: float
    brow_height_ratio: float
    eye_distance_ratio: float
    eye_width_ratio: float
    eye_height_ratio: float
    eye_angle_degrees: float
    eye_depth_ratio: float
    nose_length_ratio: float
    nose_width_ratio: float
    nose_projection_ratio: float
    nose_ridge_width_ratio: float
    cheek_width_ratio: float
    cheek_prominence_ratio: float
    mouth_width_ratio: float
    mouth_height_ratio: float
    upper_lip_thickness_ratio: float
    lower_lip_thickness_ratio: float
    jaw_width_ratio: float
    jaw_height_ratio: float
    chin_width_ratio: float
    chin_height_ratio: float
    chin_projection_ratio: float


@dataclass(frozen=True)
class PaletteUvSample:
    u_byte: int
    v_byte: int
    hex_preview: str

    def __post_init__(self) -> None:
        if not (0 <= self.u_byte <= 255 and 0 <= self.v_byte <= 255):
            raise ValueError("CK3 UV color coordinates must be within 0..255.")


@dataclass(frozen=True)
class FacialColorPalette:
    skin: PaletteUvSample
    eye: PaletteUvSample
    hair: PaletteUvSample


@dataclass(frozen=True)
class VisualAppearanceSuggestion:
    detected_sex: CharacterSex
    hairstyle_template: str
    hairstyle_index_byte: int
    beard_template: str
    beard_index_byte: int
    complexion_template: str
    complexion_intensity_byte: int
    age_template: str
    age_intensity_byte: int
    eyebrow_shape_template: str
    eyebrow_fullness_template: str
    analysis_engine: str
    visual_notes: str


@dataclass(frozen=True)
class EncodedColorGene:
    identifier: str
    dominant_u: int
    dominant_v: int
    recessive_u: int
    recessive_v: int


@dataclass(frozen=True)
class EncodedMorphOrAccessoryGene:
    identifier: str
    dominant_template: str
    dominant_value: int
    recessive_template: str
    recessive_value: int


@dataclass(frozen=True)
class PersistentDnaProfile:
    character_key: str
    sex: CharacterSex
    color_genes: tuple[EncodedColorGene, ...]
    morph_and_accessory_genes: tuple[EncodedMorphOrAccessoryGene, ...]
    geometry_ratios: FacialGeometryRatios
    symmetry_report: SymmetryAnalysisReport
    color_palette: FacialColorPalette
    appearance: VisualAppearanceSuggestion


@dataclass(frozen=True)
class DnaGenerationCommand:
    image_bytes: bytes
    image_mime_type: str = "image/jpeg"
    character_key: str = "historical_ruler"
    sex_override: CharacterSex | None = None
    enable_symmetry_correction: bool = True
    mod_profile_id: str = "vanilla"
    gemini_api_key_override: str | None = None
