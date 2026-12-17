from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT_DIRECTORY = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_RELATIVE_PATH = "assets/models/face_landmarker.task"
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"


class ApplicationSettings(BaseSettings):
    gemini_api_key: str = ""
    gemini_character_model: str = DEFAULT_GEMINI_MODEL
    gemini_vision_model: str = DEFAULT_GEMINI_MODEL
    cors_allowed_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    face_landmarker_model_path: str = DEFAULT_MODEL_RELATIVE_PATH

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_ROOT_DIRECTORY / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def resolve_allowed_origins(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_allowed_origins.split(",")
            if origin.strip()
        ]

    def resolve_face_landmarker_path(self) -> Path:
        configured_path = Path(self.face_landmarker_model_path)
        if configured_path.is_absolute():
            return configured_path
        return BACKEND_ROOT_DIRECTORY / configured_path

    def has_gemini_api_key(self) -> bool:
        return bool(self.gemini_api_key.strip())
