from io import BytesIO
from pathlib import Path
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
import numpy as np
from PIL import Image, UnidentifiedImageError
from app.domain.dna.models import LandmarkPoint3D
from app.domain.dna.ports import DetectedFaceMesh
from app.domain.errors import (
    DomainValidationError,
    ExternalServiceError,
    FaceNotDetectedError,
)


def decode_rgb_image_bytes(image_bytes: bytes) -> np.ndarray:
    if not image_bytes:
        raise DomainValidationError("Uploaded image file is empty.")
    try:
        with Image.open(BytesIO(image_bytes)) as pil_image:
            rgb_image = pil_image.convert("RGB")
            return np.ascontiguousarray(np.array(rgb_image, dtype=np.uint8))
    except (UnidentifiedImageError, OSError) as exc:
        raise DomainValidationError(
            "Uploaded file is not a valid JPG, PNG, or WebP image."
        ) from exc


class MediaPipeFacialLandmarkExtractor:
    def __init__(self, model_asset_path: Path) -> None:
        self._model_asset_path = model_asset_path

    def extract_face_mesh(self, image_bytes: bytes) -> DetectedFaceMesh:
        if not self._model_asset_path.exists():
            raise ExternalServiceError(
                f"MediaPipe FaceLandmarker model file missing at {self._model_asset_path}."
            )
        rgb_matrix = decode_rgb_image_bytes(image_bytes)
        height, width, _ = rgb_matrix.shape
        raw_landmarks = self._detect_primary_face_landmarks(rgb_matrix)
        points = tuple(
            LandmarkPoint3D(x=float(lm.x), y=float(lm.y), z=float(lm.z))
            for lm in raw_landmarks
        )
        return DetectedFaceMesh(
            landmarks=points,
            image_width=width,
            image_height=height,
        )

    def _detect_primary_face_landmarks(self, rgb_matrix: np.ndarray) -> list[object]:
        options = vision.FaceLandmarkerOptions(
            base_options=mp_python.BaseOptions(
                model_asset_path=str(self._model_asset_path)
            ),
            num_faces=1,
            min_face_detection_confidence=0.35,
            min_face_presence_confidence=0.35,
        )
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_matrix)
        with vision.FaceLandmarker.create_from_options(options) as detector:
            detection_result = detector.detect(mp_image)
        if not detection_result.face_landmarks:
            raise FaceNotDetectedError(
                "No s'ha detectat cap cara a la imatge. Puja un retrat frontal o de 3/4 on el rostre siga visible."
            )
        return list(detection_result.face_landmarks[0])
