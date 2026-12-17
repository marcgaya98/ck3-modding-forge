from dataclasses import dataclass
from typing import Annotated
from urllib.parse import urlparse
from fastapi import APIRouter, Depends, File, Form, Header, UploadFile
import httpx
from pydantic import BaseModel
from app.container import ServiceContainer
from app.domain.dna.models import CharacterSex, DnaGenerationCommand
from app.domain.errors import DomainValidationError, ExternalServiceError
from app.infrastructure.wikipedia.http_wikipedia_extractor import WIKIMEDIA_USER_AGENT
from app.presentation.dependencies import get_service_container
from app.presentation.schemas.dna_schemas import (
    DnaGenerationResponse,
    map_dna_output_to_response,
)

dna_router = APIRouter(prefix="/api/dna", tags=["Persistent DNA Generator"])
ContainerDep = Annotated[ServiceContainer, Depends(get_service_container)]
MAX_IMAGE_SIZE_BYTES = 12 * 1024 * 1024
ALLOWED_WIKIMEDIA_IMAGE_HOSTS = {"upload.wikimedia.org"}


@dataclass(frozen=True)
class DnaFormOptions:
    character_key: str
    sex_override: str | None
    enable_symmetry_correction: bool
    mod_profile_id: str


def _parse_dna_form_options(
    character_key: Annotated[str, Form()] = "historical_ruler",
    sex_override: Annotated[str | None, Form()] = None,
    enable_symmetry_correction: Annotated[bool, Form()] = True,
    mod_profile_id: Annotated[str, Form()] = "vanilla",
) -> DnaFormOptions:
    return DnaFormOptions(
        character_key=character_key,
        sex_override=sex_override,
        enable_symmetry_correction=enable_symmetry_correction,
        mod_profile_id=mod_profile_id,
    )


class WikimediaDnaRequest(BaseModel):
    portrait_url: str
    character_key: str = "historical_ruler"
    sex_override: CharacterSex | None = None
    enable_symmetry_correction: bool = True
    mod_profile_id: str = "vanilla"


@dna_router.post("/generate", response_model=DnaGenerationResponse)
async def generate_dna_from_uploaded_image(
    portrait_file: Annotated[UploadFile, File()],
    options: Annotated[DnaFormOptions, Depends(_parse_dna_form_options)],
    container: ContainerDep,
    x_gemini_api_key: Annotated[str | None, Header()] = None,
) -> DnaGenerationResponse:
    image_bytes = await _read_bounded_upload(portrait_file)
    sex_enum = _parse_optional_sex(options.sex_override)
    command = DnaGenerationCommand(
        image_bytes=image_bytes,
        image_mime_type=portrait_file.content_type or "image/jpeg",
        character_key=options.character_key,
        sex_override=sex_enum,
        enable_symmetry_correction=options.enable_symmetry_correction,
        mod_profile_id=options.mod_profile_id,
        gemini_api_key_override=x_gemini_api_key,
    )
    output = await container.generate_dna_use_case.execute(command)
    return map_dna_output_to_response(output)


@dna_router.post("/generate-from-wikimedia", response_model=DnaGenerationResponse)
async def generate_dna_from_wikimedia_portrait(
    payload: WikimediaDnaRequest,
    container: ContainerDep,
    x_gemini_api_key: Annotated[str | None, Header()] = None,
) -> DnaGenerationResponse:
    image_bytes, mime_type = await _download_wikimedia_portrait(payload.portrait_url)
    command = DnaGenerationCommand(
        image_bytes=image_bytes,
        image_mime_type=mime_type,
        character_key=payload.character_key,
        sex_override=payload.sex_override,
        enable_symmetry_correction=payload.enable_symmetry_correction,
        mod_profile_id=payload.mod_profile_id,
        gemini_api_key_override=x_gemini_api_key,
    )
    output = await container.generate_dna_use_case.execute(command)
    return map_dna_output_to_response(output)


async def _read_bounded_upload(upload: UploadFile) -> bytes:
    raw_bytes = await upload.read()
    if len(raw_bytes) > MAX_IMAGE_SIZE_BYTES:
        raise DomainValidationError("Uploaded portrait exceeds 12 MB limit.")
    return raw_bytes


def _parse_optional_sex(raw_sex: str | None) -> CharacterSex | None:
    if not raw_sex or raw_sex.strip().lower() == "auto":
        return None
    normalized = raw_sex.strip().lower()
    if normalized == CharacterSex.FEMALE.value:
        return CharacterSex.FEMALE
    if normalized == CharacterSex.MALE.value:
        return CharacterSex.MALE
    raise DomainValidationError("sex_override must be 'male', 'female', or 'auto'.")


async def _download_wikimedia_portrait(portrait_url: str) -> tuple[bytes, str]:
    parsed = urlparse(portrait_url.strip())
    if parsed.scheme != "https" or (parsed.hostname or "").lower() not in ALLOWED_WIKIMEDIA_IMAGE_HOSTS:
        raise DomainValidationError(
            "Only HTTPS portraits hosted on upload.wikimedia.org are allowed."
        )
    try:
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            response = await client.get(
                portrait_url, headers={"User-Agent": WIKIMEDIA_USER_AGENT}
            )
            response.raise_for_status()
            if len(response.content) > MAX_IMAGE_SIZE_BYTES:
                raise DomainValidationError("Remote portrait exceeds 12 MB limit.")
            content_type = response.headers.get("content-type", "image/jpeg").split(";")[0]
            return (response.content, content_type)
    except httpx.HTTPError as exc:
        raise ExternalServiceError(f"Could not download Wikimedia portrait: {exc}") from exc
