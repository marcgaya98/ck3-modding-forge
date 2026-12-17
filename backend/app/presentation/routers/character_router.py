from typing import Annotated
from fastapi import APIRouter, Depends, Header
from app.container import ServiceContainer
from app.domain.character.models import CharacterGenerationCommand
from app.presentation.dependencies import get_service_container
from app.presentation.schemas.character_schemas import (
    CharacterGenerationRequest,
    CharacterGenerationResponse,
    map_character_output_to_response,
)

character_router = APIRouter(prefix="/api/characters", tags=["Character Builder"])
ContainerDep = Annotated[ServiceContainer, Depends(get_service_container)]


@character_router.post("/generate", response_model=CharacterGenerationResponse)
async def generate_character_from_wikipedia(
    payload: CharacterGenerationRequest,
    container: ContainerDep,
    x_gemini_api_key: Annotated[str | None, Header()] = None,
) -> CharacterGenerationResponse:
    command = CharacterGenerationCommand(
        wikipedia_url=payload.wikipedia_url,
        character_id=payload.character_id,
        dynasty_id=payload.dynasty_id,
        mod_profile_id=payload.mod_profile_id,
        include_base_skills=payload.include_base_skills,
        gemini_api_key_override=x_gemini_api_key,
    )
    output = await container.generate_character_use_case.execute(command)
    return map_character_output_to_response(output)
