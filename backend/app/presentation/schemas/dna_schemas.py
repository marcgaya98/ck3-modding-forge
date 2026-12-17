from pydantic import BaseModel
from app.application.generate_dna_use_case import GeneratedDnaOutput
from app.domain.dna.models import CLAUSEWITZ_NEUTRAL_GENE_BYTE


class PaletteSampleDto(BaseModel):
    u_byte: int
    v_byte: int
    hex_preview: str


class ColorPaletteDto(BaseModel):
    skin: PaletteSampleDto
    eye: PaletteSampleDto
    hair: PaletteSampleDto


class SymmetryReportDto(BaseModel):
    estimated_yaw_degrees: float
    estimated_roll_degrees: float
    bilateral_asymmetry_ratio: float
    symmetry_correction_applied: bool


class AppearanceDetailsDto(BaseModel):
    hairstyle_template: str
    beard_template: str
    complexion_template: str
    age_template: str
    eyebrow_shape_template: str
    analysis_engine: str
    visual_notes: str


class GeneHighlightDto(BaseModel):
    identifier: str
    template: str
    value_byte: int
    deviation_from_neutral: int


class DnaGenerationResponse(BaseModel):
    character_key: str
    sex: str
    ruler_designer_script: str
    persistent_dna_script: str
    suggested_filename: str
    color_palette: ColorPaletteDto
    symmetry_report: SymmetryReportDto
    appearance: AppearanceDetailsDto
    top_gene_deviations: list[GeneHighlightDto]


def map_dna_output_to_response(output: GeneratedDnaOutput) -> DnaGenerationResponse:
    profile = output.profile
    palette = profile.color_palette
    symmetry = profile.symmetry_report
    appearance = profile.appearance
    deviations = sorted(
        (
            GeneHighlightDto(
                identifier=gene.identifier,
                template=gene.dominant_template,
                value_byte=gene.dominant_value,
                deviation_from_neutral=gene.dominant_value - CLAUSEWITZ_NEUTRAL_GENE_BYTE,
            )
            for gene in profile.morph_and_accessory_genes
            if gene.identifier.startswith("gene_")
        ),
        key=lambda item: abs(item.deviation_from_neutral),
        reverse=True,
    )[:10]
    return DnaGenerationResponse(
        character_key=profile.character_key,
        sex=profile.sex.value,
        ruler_designer_script=output.scripts.ruler_designer_script,
        persistent_dna_script=output.scripts.persistent_dna_script,
        suggested_filename=f"dna_{profile.character_key}.txt",
        color_palette=ColorPaletteDto(
            skin=PaletteSampleDto(
                u_byte=palette.skin.u_byte,
                v_byte=palette.skin.v_byte,
                hex_preview=palette.skin.hex_preview,
            ),
            eye=PaletteSampleDto(
                u_byte=palette.eye.u_byte,
                v_byte=palette.eye.v_byte,
                hex_preview=palette.eye.hex_preview,
            ),
            hair=PaletteSampleDto(
                u_byte=palette.hair.u_byte,
                v_byte=palette.hair.v_byte,
                hex_preview=palette.hair.hex_preview,
            ),
        ),
        symmetry_report=SymmetryReportDto(
            estimated_yaw_degrees=symmetry.estimated_yaw_degrees,
            estimated_roll_degrees=symmetry.estimated_roll_degrees,
            bilateral_asymmetry_ratio=symmetry.bilateral_asymmetry_ratio,
            symmetry_correction_applied=symmetry.symmetry_correction_applied,
        ),
        appearance=AppearanceDetailsDto(
            hairstyle_template=appearance.hairstyle_template,
            beard_template=appearance.beard_template,
            complexion_template=appearance.complexion_template,
            age_template=appearance.age_template,
            eyebrow_shape_template=appearance.eyebrow_shape_template,
            analysis_engine=appearance.analysis_engine,
            visual_notes=appearance.visual_notes,
        ),
        top_gene_deviations=deviations,
    )
