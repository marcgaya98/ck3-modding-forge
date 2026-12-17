from app.domain.character.models import BaseSkillSet, CharacterHistoryRecord


class ParadoxCharacterScriptSerializer:
    def serialize_character_record(self, record: CharacterHistoryRecord) -> str:
        header_lines = _build_metadata_comments(record)
        body_lines = _build_character_block_lines(record)
        return "\n".join([*header_lines, *body_lines]) + "\n"


def _build_metadata_comments(record: CharacterHistoryRecord) -> list[str]:
    biography = record.source_biography
    lines = [
        f"# {biography.full_title}",
        f"# Source: {biography.source_url}",
    ]
    if record.dynasty_name_comment:
        lines.append(f"# Dynasty / House: {record.dynasty_name_comment}")
    family_notes = _format_family_reference_comment(
        biography.father_name,
        biography.mother_name,
    )
    if family_notes:
        lines.append(family_notes)
    return lines


def _format_family_reference_comment(
    father_name: str | None,
    mother_name: str | None,
) -> str | None:
    parts: list[str] = []
    if father_name:
        parts.append(f"Father: {father_name}")
    if mother_name:
        parts.append(f"Mother: {mother_name}")
    return f"# {' | '.join(parts)}" if parts else None


def _build_character_block_lines(record: CharacterHistoryRecord) -> list[str]:
    lines = [
        f"{record.character_id} = {{",
        f'\tname = "{record.given_name}"',
    ]
    if record.is_female:
        lines.append("\tfemale = yes")
    if record.dynasty_id is not None:
        lines.append(f"\tdynasty = {record.dynasty_id}")
    lines.append(f'\treligion = "{record.religion_id}"')
    lines.append(f'\tculture = "{record.culture_id}"')
    if record.base_skills is not None:
        lines.extend(_format_base_skill_lines(record.base_skills))
    lines.extend(_format_trait_lines(record))
    lines.extend(_format_lifecycle_blocks(record))
    lines.append("}")
    return lines


def _format_base_skill_lines(skills: BaseSkillSet) -> list[str]:
    return [
        f"\tdiplomacy = {skills.diplomacy}",
        f"\tmartial = {skills.martial}",
        f"\tstewardship = {skills.stewardship}",
        f"\tintrigue = {skills.intrigue}",
        f"\tlearning = {skills.learning}",
        f"\tprowess = {skills.prowess}",
    ]


def _format_trait_lines(record: CharacterHistoryRecord) -> list[str]:
    ordered_traits = (
        record.education_trait_id,
        *record.personality_trait_ids,
        *record.secondary_trait_ids,
    )
    return [f"\ttrait = {trait_id}" for trait_id in ordered_traits]


def _format_lifecycle_blocks(record: CharacterHistoryRecord) -> list[str]:
    lines = [
        f"\t{record.birth_date.format_clausewitz()} = {{",
        "\t\tbirth = yes",
        "\t}",
    ]
    if record.death_date is not None:
        lines.extend(
            [
                f"\t{record.death_date.format_clausewitz()} = {{",
                "\t\tdeath = yes",
                "\t}",
            ]
        )
    return lines
