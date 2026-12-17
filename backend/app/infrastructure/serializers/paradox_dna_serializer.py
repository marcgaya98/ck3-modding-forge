from app.domain.dna.models import (
    EncodedColorGene,
    EncodedMorphOrAccessoryGene,
    PersistentDnaProfile,
)
from app.domain.dna.ports import SerializedDnaScripts


class ParadoxDnaScriptSerializer:
    def serialize_dna_profile(
        self,
        profile: PersistentDnaProfile,
    ) -> SerializedDnaScripts:
        gene_lines = _format_all_gene_entries(profile)
        return SerializedDnaScripts(
            ruler_designer_script=_build_ruler_designer_block(profile, gene_lines),
            persistent_dna_script=_build_persistent_dna_block(profile, gene_lines),
        )


def _format_all_gene_entries(profile: PersistentDnaProfile) -> list[str]:
    lines = [_format_color_gene_line(gene) for gene in profile.color_genes]
    lines.extend(
        _format_morph_gene_line(gene) for gene in profile.morph_and_accessory_genes
    )
    return lines


def _format_color_gene_line(gene: EncodedColorGene) -> str:
    return (
        f"{gene.identifier}={{ "
        f"{gene.dominant_u} {gene.dominant_v} "
        f"{gene.recessive_u} {gene.recessive_v} }}"
    )


def _format_morph_gene_line(gene: EncodedMorphOrAccessoryGene) -> str:
    return (
        f'{gene.identifier}={{ "{gene.dominant_template}" {gene.dominant_value} '
        f'"{gene.recessive_template}" {gene.recessive_value} }}'
    )


def _build_ruler_designer_block(
    profile: PersistentDnaProfile,
    gene_lines: list[str],
) -> str:
    block_key = (
        profile.character_key
        if profile.character_key.startswith("ruler_designer_")
        else f"ruler_designer_{profile.character_key}"
    )
    indented_genes = [f"\t\t{line}" for line in gene_lines]
    return "\n".join(
        [
            f"{block_key}={{",
            f"\ttype={profile.sex.value}",
            "\tid=0",
            "\tgenes={",
            *indented_genes,
            "\t}",
            "}",
            "",
        ]
    )


def _build_persistent_dna_block(
    profile: PersistentDnaProfile,
    gene_lines: list[str],
) -> str:
    dna_key = (
        profile.character_key
        if profile.character_key.endswith("_dna")
        else f"{profile.character_key}_dna"
    )
    indented_genes = [f"\t\t\t{line}" for line in gene_lines]
    return "\n".join(
        [
            f"# Persistent DNA for common/dna_data/ (Symmetry yaw: {profile.symmetry_report.estimated_yaw_degrees} deg)",
            f"{dna_key} = {{",
            "\tportrait_info = {",
            "\t\tgenes = {",
            *indented_genes,
            "\t\t}",
            "\t}",
            "\tenabled = yes",
            "}",
            "",
        ]
    )
