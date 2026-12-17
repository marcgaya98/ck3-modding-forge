from dataclasses import dataclass
import math
from app.domain.dna.models import (
    CANONICAL_FACE_MESH_MIN_POINTS,
    FacialGeometryRatios,
    LandmarkPoint3D,
    SymmetryAnalysisReport,
)
from app.domain.dna.ports import DetectedFaceMesh
from app.domain.errors import DomainValidationError

IDX_FOREHEAD_TOP = 10
IDX_CHIN_BOTTOM = 152
IDX_NASION = 168
IDX_NOSE_TIP = 1
IDX_SUBNASALE = 2
IDX_UPPER_LIP_TOP = 0
IDX_MOUTH_CENTER_UPPER = 13
IDX_MOUTH_CENTER_LOWER = 14
IDX_LOWER_LIP_BOTTOM = 17

IDX_LEFT_CHEEK_OUTER = 234
IDX_RIGHT_CHEEK_OUTER = 454
IDX_LEFT_JAW = 172
IDX_RIGHT_JAW = 397
IDX_LEFT_CHIN = 149
IDX_RIGHT_CHIN = 378
IDX_LEFT_FOREHEAD = 54
IDX_RIGHT_FOREHEAD = 284
IDX_LEFT_BROW = 105
IDX_RIGHT_BROW = 334
IDX_LEFT_EYE_OUTER = 33
IDX_LEFT_EYE_INNER = 133
IDX_RIGHT_EYE_INNER = 362
IDX_RIGHT_EYE_OUTER = 263
IDX_LEFT_EYE_TOP = 159
IDX_LEFT_EYE_BOTTOM = 145
IDX_RIGHT_EYE_TOP = 386
IDX_RIGHT_EYE_BOTTOM = 374
IDX_LEFT_NOSTRIL = 98
IDX_RIGHT_NOSTRIL = 327
IDX_LEFT_NOSE_RIDGE = 193
IDX_RIGHT_NOSE_RIDGE = 417
IDX_LEFT_MOUTH = 61
IDX_RIGHT_MOUTH = 291
IDX_LEFT_CHEEK_SURFACE = 50
IDX_RIGHT_CHEEK_SURFACE = 280

EPSILON = 1e-6
YAW_CORRECTION_THRESHOLD_DEGREES = 3.0


def measure_facial_geometry(
    face_mesh: DetectedFaceMesh,
    enable_symmetry_correction: bool = True,
) -> tuple[FacialGeometryRatios, SymmetryAnalysisReport]:
    if len(face_mesh.landmarks) < CANONICAL_FACE_MESH_MIN_POINTS:
        raise DomainValidationError(
            f"Expected at least {CANONICAL_FACE_MESH_MIN_POINTS} landmarks, got {len(face_mesh.landmarks)}."
        )
    metric_points = _scale_landmarks_to_aspect(face_mesh)
    report = _analyze_pose_and_asymmetry(metric_points, enable_symmetry_correction)
    aligned_points = (
        _compensate_pose_rotation(metric_points, report)
        if report.symmetry_correction_applied
        else metric_points
    )
    ratios = _compute_ratios_from_points(aligned_points, report.symmetry_correction_applied)
    return (ratios, report)


def _scale_landmarks_to_aspect(
    face_mesh: DetectedFaceMesh,
) -> tuple[LandmarkPoint3D, ...]:
    aspect = face_mesh.image_width / max(1, face_mesh.image_height)
    return tuple(
        LandmarkPoint3D(x=point.x * aspect, y=point.y, z=point.z * aspect)
        for point in face_mesh.landmarks
    )


def _analyze_pose_and_asymmetry(
    points: tuple[LandmarkPoint3D, ...],
    enable_correction: bool,
) -> SymmetryAnalysisReport:
    left_eye = points[IDX_LEFT_EYE_INNER]
    right_eye = points[IDX_RIGHT_EYE_INNER]
    roll_rad = math.atan2(right_eye.y - left_eye.y, max(EPSILON, right_eye.x - left_eye.x))
    left_cheek = points[IDX_LEFT_CHEEK_OUTER]
    right_cheek = points[IDX_RIGHT_CHEEK_OUTER]
    nasion = points[IDX_NASION]
    left_half = max(EPSILON, abs(nasion.x - left_cheek.x))
    right_half = max(EPSILON, abs(right_cheek.x - nasion.x))
    asymmetry_ratio = abs(left_half - right_half) / max(left_half, right_half)
    cheek_span_x = max(EPSILON, right_cheek.x - left_cheek.x)
    yaw_from_z = math.atan2(right_cheek.z - left_cheek.z, cheek_span_x)
    yaw_from_2d = math.asin(max(-0.85, min(0.85, (left_half - right_half) / (left_half + right_half))))
    yaw_deg = math.degrees(0.6 * yaw_from_z + 0.4 * yaw_from_2d)
    should_apply = enable_correction and (
        abs(yaw_deg) >= YAW_CORRECTION_THRESHOLD_DEGREES or asymmetry_ratio >= 0.06
    )
    return SymmetryAnalysisReport(
        estimated_yaw_degrees=round(yaw_deg, 2),
        estimated_roll_degrees=round(math.degrees(roll_rad), 2),
        bilateral_asymmetry_ratio=round(asymmetry_ratio, 4),
        symmetry_correction_applied=should_apply,
    )


def _compensate_pose_rotation(
    points: tuple[LandmarkPoint3D, ...],
    report: SymmetryAnalysisReport,
) -> tuple[LandmarkPoint3D, ...]:
    center = points[IDX_NASION]
    roll_rad = -math.radians(report.estimated_roll_degrees)
    yaw_rad = -math.radians(report.estimated_yaw_degrees)
    cos_r, sin_r = math.cos(roll_rad), math.sin(roll_rad)
    cos_y, sin_y = math.cos(yaw_rad), math.sin(yaw_rad)
    rotated: list[LandmarkPoint3D] = []
    for pt in points:
        dx, dy, dz = pt.x - center.x, pt.y - center.y, pt.z - center.z
        rx = dx * cos_r - dy * sin_r
        ry = dx * sin_r + dy * cos_r
        fx = rx * cos_y - dz * sin_y
        fz = rx * sin_y + dz * cos_y
        rotated.append(LandmarkPoint3D(center.x + fx, center.y + ry, center.z + fz))
    return tuple(rotated)


@dataclass(frozen=True)
class _SagittalPlane:
    midline_x: float
    symmetrize: bool


def _compute_ratios_from_points(
    pts: tuple[LandmarkPoint3D, ...],
    symmetrize: bool,
) -> FacialGeometryRatios:
    mid_x = (
        pts[IDX_FOREHEAD_TOP].x
        + pts[IDX_NASION].x
        + pts[IDX_SUBNASALE].x
        + pts[IDX_CHIN_BOTTOM].x
    ) / 4.0
    plane = _SagittalPlane(midline_x=mid_x, symmetrize=symmetrize)
    face_height = max(EPSILON, pts[IDX_CHIN_BOTTOM].y - pts[IDX_FOREHEAD_TOP].y)
    face_width = max(
        EPSILON,
        _bilateral_span(pts[IDX_LEFT_CHEEK_OUTER], pts[IDX_RIGHT_CHEEK_OUTER], plane),
    )
    eye_left_center = _midpoint(pts[IDX_LEFT_EYE_OUTER], pts[IDX_LEFT_EYE_INNER])
    eye_right_center = _midpoint(pts[IDX_RIGHT_EYE_INNER], pts[IDX_RIGHT_EYE_OUTER])
    eye_width_avg = (
        _distance_2d(pts[IDX_LEFT_EYE_OUTER], pts[IDX_LEFT_EYE_INNER])
        + _distance_2d(pts[IDX_RIGHT_EYE_INNER], pts[IDX_RIGHT_EYE_OUTER])
    ) / 2.0
    eye_height_avg = (
        abs(pts[IDX_LEFT_EYE_BOTTOM].y - pts[IDX_LEFT_EYE_TOP].y)
        + abs(pts[IDX_RIGHT_EYE_BOTTOM].y - pts[IDX_RIGHT_EYE_TOP].y)
    ) / 2.0
    cheek_z = (pts[IDX_LEFT_CHEEK_SURFACE].z + pts[IDX_RIGHT_CHEEK_SURFACE].z) / 2.0
    outer_cheek_z = (pts[IDX_LEFT_CHEEK_OUTER].z + pts[IDX_RIGHT_CHEEK_OUTER].z) / 2.0
    return FacialGeometryRatios(
        head_width_to_height=face_width / face_height,
        forehead_height_ratio=max(0.0, pts[IDX_NASION].y - pts[IDX_FOREHEAD_TOP].y) / face_height,
        forehead_width_ratio=_bilateral_span(pts[IDX_LEFT_FOREHEAD], pts[IDX_RIGHT_FOREHEAD], plane) / face_width,
        brow_height_ratio=(((eye_left_center.y - pts[IDX_LEFT_BROW].y) + (eye_right_center.y - pts[IDX_RIGHT_BROW].y)) / 2.0) / face_height,
        eye_distance_ratio=_bilateral_span(eye_left_center, eye_right_center, plane) / face_width,
        eye_width_ratio=eye_width_avg / face_width,
        eye_height_ratio=eye_height_avg / face_height,
        eye_angle_degrees=_average_eye_tilt_degrees(pts),
        eye_depth_ratio=((eye_left_center.z + eye_right_center.z) / 2.0 - pts[IDX_NASION].z) / face_width,
        nose_length_ratio=max(0.0, pts[IDX_SUBNASALE].y - pts[IDX_NASION].y) / face_height,
        nose_width_ratio=_bilateral_span(pts[IDX_LEFT_NOSTRIL], pts[IDX_RIGHT_NOSTRIL], plane) / face_width,
        nose_projection_ratio=(pts[IDX_SUBNASALE].z - pts[IDX_NOSE_TIP].z) / face_width,
        nose_ridge_width_ratio=_bilateral_span(pts[IDX_LEFT_NOSE_RIDGE], pts[IDX_RIGHT_NOSE_RIDGE], plane) / face_width,
        cheek_width_ratio=face_width / face_height,
        cheek_prominence_ratio=(outer_cheek_z - cheek_z) / face_width,
        mouth_width_ratio=_bilateral_span(pts[IDX_LEFT_MOUTH], pts[IDX_RIGHT_MOUTH], plane) / face_width,
        mouth_height_ratio=((pts[IDX_MOUTH_CENTER_UPPER].y - pts[IDX_SUBNASALE].y) / face_height),
        upper_lip_thickness_ratio=max(0.0, pts[IDX_MOUTH_CENTER_UPPER].y - pts[IDX_UPPER_LIP_TOP].y) / face_height,
        lower_lip_thickness_ratio=max(0.0, pts[IDX_LOWER_LIP_BOTTOM].y - pts[IDX_MOUTH_CENTER_LOWER].y) / face_height,
        jaw_width_ratio=_bilateral_span(pts[IDX_LEFT_JAW], pts[IDX_RIGHT_JAW], plane) / face_width,
        jaw_height_ratio=max(0.0, pts[IDX_CHIN_BOTTOM].y - ((pts[IDX_LEFT_JAW].y + pts[IDX_RIGHT_JAW].y) / 2.0)) / face_height,
        chin_width_ratio=_bilateral_span(pts[IDX_LEFT_CHIN], pts[IDX_RIGHT_CHIN], plane) / face_width,
        chin_height_ratio=max(0.0, pts[IDX_CHIN_BOTTOM].y - pts[IDX_LOWER_LIP_BOTTOM].y) / face_height,
        chin_projection_ratio=(pts[IDX_SUBNASALE].z - pts[IDX_CHIN_BOTTOM].z) / face_width,
    )


def _bilateral_span(
    left_pt: LandmarkPoint3D,
    right_pt: LandmarkPoint3D,
    plane: _SagittalPlane,
) -> float:
    if not plane.symmetrize:
        return max(EPSILON, abs(right_pt.x - left_pt.x))
    left_dist = abs(plane.midline_x - left_pt.x)
    right_dist = abs(right_pt.x - plane.midline_x)
    return max(EPSILON, left_dist + right_dist)


def _average_eye_tilt_degrees(pts: tuple[LandmarkPoint3D, ...]) -> float:
    left_tilt = math.degrees(
        math.atan2(
            pts[IDX_LEFT_EYE_INNER].y - pts[IDX_LEFT_EYE_OUTER].y,
            max(EPSILON, pts[IDX_LEFT_EYE_INNER].x - pts[IDX_LEFT_EYE_OUTER].x),
        )
    )
    right_tilt = math.degrees(
        math.atan2(
            pts[IDX_RIGHT_EYE_INNER].y - pts[IDX_RIGHT_EYE_OUTER].y,
            max(EPSILON, pts[IDX_RIGHT_EYE_OUTER].x - pts[IDX_RIGHT_EYE_INNER].x),
        )
    )
    return -((left_tilt + right_tilt) / 2.0)


def _midpoint(first: LandmarkPoint3D, second: LandmarkPoint3D) -> LandmarkPoint3D:
    return LandmarkPoint3D(
        x=(first.x + second.x) / 2.0,
        y=(first.y + second.y) / 2.0,
        z=(first.z + second.z) / 2.0,
    )


def _distance_2d(first: LandmarkPoint3D, second: LandmarkPoint3D) -> float:
    return math.hypot(second.x - first.x, second.y - first.y)
