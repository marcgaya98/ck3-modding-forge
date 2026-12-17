from collections.abc import Callable
from dataclasses import dataclass
from app.domain.catalog.models import CatalogSnapshot, GeneCategory, GeneDefinition
from app.domain.dna.models import (
    CLAUSEWITZ_MAX_GENE_BYTE,
    CLAUSEWITZ_MIN_GENE_BYTE,
    CLAUSEWITZ_NEUTRAL_GENE_BYTE,
    CharacterSex,
    EncodedColorGene,
    EncodedMorphOrAccessoryGene,
    FacialColorPalette,
    FacialGeometryRatios,
    PersistentDnaProfile,
    SymmetryAnalysisReport,
    VisualAppearanceSuggestion,
    clamp_gene_byte,
)


@dataclass(frozen=True)
class GeneRatioMappingRule:
    gene_identifier: str
    ratio_selector: Callable[[FacialGeometryRatios], float]
    low_anchor: float
    neutral_anchor: float
    high_anchor: float

    def evaluate_byte(self, ratios: FacialGeometryRatios) -> int:
        measured = self.ratio_selector(ratios)
        if measured <= self.neutral_anchor:
            span = max(1e-6, self.neutral_anchor - self.low_anchor)
            progress = (measured - self.low_anchor) / span
            scaled = CLAUSEWITZ_MIN_GENE_BYTE + progress * CLAUSEWITZ_NEUTRAL_GENE_BYTE
            return clamp_gene_byte(scaled)
        span = max(1e-6, self.high_anchor - self.neutral_anchor)
        progress = (measured - self.neutral_anchor) / span
        upper_span = CLAUSEWITZ_MAX_GENE_BYTE - CLAUSEWITZ_NEUTRAL_GENE_BYTE
        scaled = CLAUSEWITZ_NEUTRAL_GENE_BYTE + progress * upper_span
        return clamp_gene_byte(scaled)


MORPH_GENE_MAPPING_RULES: tuple[GeneRatioMappingRule, ...] = (
    GeneRatioMappingRule("gene_head_width", lambda r: r.head_width_to_height, 0.64, 0.78, 0.94),
    GeneRatioMappingRule("gene_head_height", lambda r: 1.0 / max(0.4, r.head_width_to_height), 1.06, 1.28, 1.52),
    GeneRatioMappingRule("gene_forehead_height", lambda r: r.forehead_height_ratio, 0.22, 0.31, 0.40),
    GeneRatioMappingRule("gene_forehead_width", lambda r: r.forehead_width_ratio, 0.74, 0.88, 1.02),
    GeneRatioMappingRule("gene_forehead_brow_height", lambda r: r.brow_height_ratio, 0.04, 0.08, 0.13),
    GeneRatioMappingRule("gene_eye_distance", lambda r: r.eye_distance_ratio, 0.36, 0.46, 0.56),
    GeneRatioMappingRule("gene_bs_eye_size", lambda r: r.eye_width_ratio, 0.16, 0.22, 0.28),
    GeneRatioMappingRule("gene_eye_height", lambda r: r.eye_height_ratio, 0.03, 0.055, 0.085),
    GeneRatioMappingRule("gene_eye_angle", lambda r: r.eye_angle_degrees, -10.0, 1.5, 13.0),
    GeneRatioMappingRule("gene_eye_depth", lambda r: r.eye_depth_ratio, -0.04, 0.04, 0.12),
    GeneRatioMappingRule("gene_bs_nose_length", lambda r: r.nose_length_ratio, 0.21, 0.29, 0.38),
    GeneRatioMappingRule("gene_bs_nose_nostril_width", lambda r: r.nose_width_ratio, 0.18, 0.26, 0.35),
    GeneRatioMappingRule("gene_bs_nose_forward", lambda r: r.nose_projection_ratio, 0.06, 0.13, 0.21),
    GeneRatioMappingRule("gene_bs_nose_ridge_width", lambda r: r.nose_ridge_width_ratio, 0.08, 0.14, 0.21),
    GeneRatioMappingRule("gene_bs_nose_size", lambda r: (r.nose_length_ratio + r.nose_width_ratio) / 2.0, 0.20, 0.275, 0.36),
    GeneRatioMappingRule("gene_bs_cheek_width", lambda r: r.cheek_width_ratio, 0.65, 0.78, 0.92),
    GeneRatioMappingRule("gene_bs_cheek_forward", lambda r: r.cheek_prominence_ratio, 0.04, 0.11, 0.19),
    GeneRatioMappingRule("gene_mouth_width", lambda r: r.mouth_width_ratio, 0.28, 0.38, 0.49),
    GeneRatioMappingRule("gene_mouth_height", lambda r: 1.0 - r.mouth_height_ratio, 0.86, 0.91, 0.96),
    GeneRatioMappingRule("gene_mouth_upper_lip_size", lambda r: r.upper_lip_thickness_ratio, 0.015, 0.035, 0.065),
    GeneRatioMappingRule("gene_mouth_lower_lip_size", lambda r: r.lower_lip_thickness_ratio, 0.020, 0.045, 0.080),
    GeneRatioMappingRule("gene_jaw_width", lambda r: r.jaw_width_ratio, 0.62, 0.78, 0.94),
    GeneRatioMappingRule("gene_jaw_height", lambda r: r.jaw_height_ratio, 0.10, 0.18, 0.27),
    GeneRatioMappingRule("gene_chin_width", lambda r: r.chin_width_ratio, 0.30, 0.44, 0.58),
    GeneRatioMappingRule("gene_chin_height", lambda r: r.chin_height_ratio, 0.11, 0.17, 0.24),
    GeneRatioMappingRule("gene_chin_forward", lambda r: r.chin_projection_ratio, -0.08, 0.0, 0.08),
)


@dataclass(frozen=True)
class DnaSynthesisContext:
    character_key: str
    sex: CharacterSex
    ratios: FacialGeometryRatios
    symmetry_report: SymmetryAnalysisReport
    color_palette: FacialColorPalette
    appearance: VisualAppearanceSuggestion


def translate_measurements_to_dna_profile(
    synthesis: DnaSynthesisContext,
    catalog: CatalogSnapshot,
) -> PersistentDnaProfile:
    color_genes = _encode_color_genes(synthesis.color_palette)
    rule_index = {rule.gene_identifier: rule for rule in MORPH_GENE_MAPPING_RULES}
    morph_and_accessory: list[EncodedMorphOrAccessoryGene] = []
    for gene_def in catalog.genes:
        if gene_def.category == GeneCategory.COLOR:
            continue
        encoded = _encode_single_gene(gene_def, synthesis, rule_index)
        morph_and_accessory.append(encoded)
    return PersistentDnaProfile(
        character_key=_sanitize_dna_key(synthesis.character_key),
        sex=synthesis.sex,
        color_genes=color_genes,
        morph_and_accessory_genes=tuple(morph_and_accessory),
        geometry_ratios=synthesis.ratios,
        symmetry_report=synthesis.symmetry_report,
        color_palette=synthesis.color_palette,
        appearance=synthesis.appearance,
    )


def _encode_color_genes(
    palette: FacialColorPalette,
) -> tuple[EncodedColorGene, ...]:
    return (
        EncodedColorGene(
            identifier="hair_color",
            dominant_u=palette.hair.u_byte,
            dominant_v=palette.hair.v_byte,
            recessive_u=palette.hair.u_byte,
            recessive_v=palette.hair.v_byte,
        ),
        EncodedColorGene(
            identifier="skin_color",
            dominant_u=palette.skin.u_byte,
            dominant_v=palette.skin.v_byte,
            recessive_u=palette.skin.u_byte,
            recessive_v=palette.skin.v_byte,
        ),
        EncodedColorGene(
            identifier="eye_color",
            dominant_u=palette.eye.u_byte,
            dominant_v=palette.eye.v_byte,
            recessive_u=palette.eye.u_byte,
            recessive_v=palette.eye.v_byte,
        ),
    )


def _encode_single_gene(
    gene_def: GeneDefinition,
    synthesis: DnaSynthesisContext,
    rule_index: dict[str, GeneRatioMappingRule],
) -> EncodedMorphOrAccessoryGene:
    if gene_def.category == GeneCategory.ACCESSORY:
        return _encode_accessory_gene(gene_def, synthesis.appearance, synthesis.sex)
    rule = rule_index.get(gene_def.identifier)
    value_byte = (
        rule.evaluate_byte(synthesis.ratios)
        if rule is not None
        else gene_def.neutral_value
    )
    selected_template = (
        gene_def.negative_template
        if value_byte < CLAUSEWITZ_NEUTRAL_GENE_BYTE
        else gene_def.positive_template
    )
    return EncodedMorphOrAccessoryGene(
        identifier=gene_def.identifier,
        dominant_template=selected_template,
        dominant_value=value_byte,
        recessive_template=selected_template,
        recessive_value=value_byte,
    )


def _encode_accessory_gene(
    gene_def: GeneDefinition,
    appearance: VisualAppearanceSuggestion,
    sex: CharacterSex,
) -> EncodedMorphOrAccessoryGene:
    beard_template = "no_beard" if sex == CharacterSex.FEMALE else appearance.beard_template
    beard_value = 0 if beard_template == "no_beard" else appearance.beard_index_byte
    accessory_overrides: dict[str, tuple[str, int]] = {
        "complexion": (appearance.complexion_template, appearance.complexion_intensity_byte),
        "gene_age": (appearance.age_template, appearance.age_intensity_byte),
        "hairstyles": (appearance.hairstyle_template, appearance.hairstyle_index_byte),
        "beards": (beard_template, beard_value),
        "gene_eyebrows_shape": (appearance.eyebrow_shape_template, CLAUSEWITZ_NEUTRAL_GENE_BYTE),
        "gene_eyebrows_fullness": (appearance.eyebrow_fullness_template, CLAUSEWITZ_NEUTRAL_GENE_BYTE),
    }
    template, value_byte = accessory_overrides.get(
        gene_def.identifier,
        (gene_def.positive_template, gene_def.neutral_value),
    )
    valid_template = _ensure_allowed_template(template, gene_def)
    return EncodedMorphOrAccessoryGene(
        identifier=gene_def.identifier,
        dominant_template=valid_template,
        dominant_value=clamp_gene_byte(value_byte),
        recessive_template=valid_template,
        recessive_value=clamp_gene_byte(value_byte),
    )


def _ensure_allowed_template(candidate: str, gene_def: GeneDefinition) -> str:
    if not gene_def.available_templates or candidate in gene_def.available_templates:
        return candidate
    return gene_def.positive_template


def _sanitize_dna_key(raw_key: str) -> str:
    cleaned = "".join(
        ch.lower() if ch.isalnum() else "_" for ch in raw_key.strip()
    ).strip("_")
    return cleaned or "historical_ruler"
