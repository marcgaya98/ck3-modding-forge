import colorsys
import numpy as np
from app.domain.dna.models import (
    FacialColorPalette,
    LandmarkPoint3D,
    PaletteUvSample,
    clamp_gene_byte,
)
from app.domain.dna.ports import DetectedFaceMesh
from app.infrastructure.vision.mediapipe_landmark_extractor import decode_rgb_image_bytes

IDX_FOREHEAD_TOP = 10
IDX_CHIN_BOTTOM = 152
IDX_LEFT_CHEEK = 50
IDX_RIGHT_CHEEK = 280
IDX_LEFT_EYE_OUTER = 33
IDX_LEFT_EYE_INNER = 133
IDX_RIGHT_EYE_INNER = 362
IDX_RIGHT_EYE_OUTER = 263
IDX_LEFT_IRIS = 468
IDX_RIGHT_IRIS = 473


class OpenCvFacialColorSampler:
    def sample_color_palette(
        self,
        image_bytes: bytes,
        face_mesh: DetectedFaceMesh,
    ) -> FacialColorPalette:
        rgb_matrix = decode_rgb_image_bytes(image_bytes)
        skin_rgb = _sample_skin_rgb(rgb_matrix, face_mesh.landmarks)
        eye_rgb = _sample_iris_rgb(rgb_matrix, face_mesh.landmarks)
        hair_rgb = _sample_hair_crown_rgb(rgb_matrix, face_mesh.landmarks)
        return FacialColorPalette(
            skin=_map_skin_rgb_to_uv(skin_rgb),
            eye=_map_eye_rgb_to_uv(eye_rgb),
            hair=_map_hair_rgb_to_uv(hair_rgb),
        )


def _sample_skin_rgb(
    rgb_matrix: np.ndarray,
    landmarks: tuple[LandmarkPoint3D, ...],
) -> tuple[int, int, int]:
    left_patch = _extract_patch_around_point(rgb_matrix, landmarks[IDX_LEFT_CHEEK], 0.03)
    right_patch = _extract_patch_around_point(rgb_matrix, landmarks[IDX_RIGHT_CHEEK], 0.03)
    combined = np.concatenate([left_patch, right_patch], axis=0)
    return _compute_robust_median_rgb(combined)


def _sample_iris_rgb(
    rgb_matrix: np.ndarray,
    landmarks: tuple[LandmarkPoint3D, ...],
) -> tuple[int, int, int]:
    if len(landmarks) > IDX_RIGHT_IRIS:
        left_center = landmarks[IDX_LEFT_IRIS]
        right_center = landmarks[IDX_RIGHT_IRIS]
    else:
        left_center = _midpoint_landmark(landmarks[IDX_LEFT_EYE_OUTER], landmarks[IDX_LEFT_EYE_INNER])
        right_center = _midpoint_landmark(landmarks[IDX_RIGHT_EYE_INNER], landmarks[IDX_RIGHT_EYE_OUTER])
    left_patch = _extract_patch_around_point(rgb_matrix, left_center, 0.012)
    right_patch = _extract_patch_around_point(rgb_matrix, right_center, 0.012)
    combined = np.concatenate([left_patch, right_patch], axis=0)
    # Exclude bright white sclera reflections (>225 luminance) when darker iris pixels exist
    luminance = combined.mean(axis=1)
    iris_candidates = combined[luminance < 215]
    usable = iris_candidates if len(iris_candidates) >= 4 else combined
    return _compute_robust_median_rgb(usable)


def _sample_hair_crown_rgb(
    rgb_matrix: np.ndarray,
    landmarks: tuple[LandmarkPoint3D, ...],
) -> tuple[int, int, int]:
    forehead = landmarks[IDX_FOREHEAD_TOP]
    chin = landmarks[IDX_CHIN_BOTTOM]
    face_span_y = max(0.05, chin.y - forehead.y)
    crown_y = max(0.02, forehead.y - 0.25 * face_span_y)
    crown_point = LandmarkPoint3D(x=forehead.x, y=crown_y, z=forehead.z)
    patch = _extract_patch_around_point(rgb_matrix, crown_point, 0.035)
    return _compute_robust_median_rgb(patch)


def _extract_patch_around_point(
    rgb_matrix: np.ndarray,
    normalized_point: LandmarkPoint3D,
    radius_fraction: float,
) -> np.ndarray:
    height, width, _ = rgb_matrix.shape
    center_x = int(np.clip(normalized_point.x * width, 0, width - 1))
    center_y = int(np.clip(normalized_point.y * height, 0, height - 1))
    radius_px = max(2, int(min(width, height) * radius_fraction))
    x_start = max(0, center_x - radius_px)
    x_end = min(width, center_x + radius_px + 1)
    y_start = max(0, center_y - radius_px)
    y_end = min(height, center_y + radius_px + 1)
    patch = rgb_matrix[y_start:y_end, x_start:x_end]
    return patch.reshape(-1, 3)


def _compute_robust_median_rgb(pixels: np.ndarray) -> tuple[int, int, int]:
    if len(pixels) == 0:
        return (160, 125, 105)
    median_vec = np.median(pixels, axis=0)
    return (int(median_vec[0]), int(median_vec[1]), int(median_vec[2]))


def _map_skin_rgb_to_uv(rgb: tuple[int, int, int]) -> PaletteUvSample:
    hue, saturation, value = _rgb_to_hsv_unit(rgb)
    # CK3 skin palette: U = cool pink (low) to warm golden/olive (high); V = pale (low) to deep dark (high)
    warmth_u = clamp_gene_byte((hue * 6.0) * 140 + saturation * 95)
    melanin_v = clamp_gene_byte((1.0 - value) * 245)
    return PaletteUvSample(u_byte=warmth_u, v_byte=melanin_v, hex_preview=_rgb_to_hex(rgb))


def _map_hair_rgb_to_uv(rgb: tuple[int, int, int]) -> PaletteUvSample:
    _, saturation, value = _rgb_to_hsv_unit(rgb)
    redness_ratio = (rgb[0] - rgb[2]) / 255.0
    # CK3 hair palette: U = ash/grey (low) -> golden/brown (mid) -> auburn/red (high); V = blonde (low) -> black (high)
    hue_u = clamp_gene_byte(55 + saturation * 130 + max(0.0, redness_ratio) * 70)
    darkness_v = clamp_gene_byte((1.0 - value) * 255)
    return PaletteUvSample(u_byte=hue_u, v_byte=darkness_v, hex_preview=_rgb_to_hex(rgb))


def _map_eye_rgb_to_uv(rgb: tuple[int, int, int]) -> PaletteUvSample:
    hue, saturation, value = _rgb_to_hsv_unit(rgb)
    # CK3 eye palette: blue (0.55..0.70 hue) -> low U; green (0.22..0.45) -> mid U; brown/amber (0.0..0.15) -> high U
    if 0.50 <= hue <= 0.75:
        eye_u = clamp_gene_byte(35 + saturation * 50)
    elif 0.20 <= hue < 0.50:
        eye_u = clamp_gene_byte(115 + saturation * 45)
    else:
        eye_u = clamp_gene_byte(185 + saturation * 60)
    eye_v = clamp_gene_byte((1.0 - value) * 240)
    return PaletteUvSample(u_byte=eye_u, v_byte=eye_v, hex_preview=_rgb_to_hex(rgb))


def _rgb_to_hsv_unit(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
    return colorsys.rgb_to_hsv(rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)


def _rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def _midpoint_landmark(first: LandmarkPoint3D, second: LandmarkPoint3D) -> LandmarkPoint3D:
    return LandmarkPoint3D(
        x=(first.x + second.x) / 2.0,
        y=(first.y + second.y) / 2.0,
        z=(first.z + second.z) / 2.0,
    )
