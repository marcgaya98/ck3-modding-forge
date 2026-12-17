from dataclasses import dataclass
from typing import Protocol
from app.domain.catalog.models import (
    ClausewitzImportCategory,
    CultureDefinition,
    GeneCategory,
    GeneDefinition,
    ParsedClausewitzCatalogBatch,
    ReligionDefinition,
    TraitCategory,
    TraitDefinition,
)
from app.domain.errors import ClausewitzParseError
from app.infrastructure.catalog.clausewitz_tokenizer import (
    ClausewitzToken,
    ClausewitzTokenKind,
    tokenize_clausewitz_script,
)

type ClausewitzValue = str | ClausewitzBlock


@dataclass(frozen=True)
class ClausewitzAssignment:
    key: str
    operator: str
    value: ClausewitzValue


@dataclass(frozen=True)
class ClausewitzBlock:
    assignments: tuple[ClausewitzAssignment, ...] = ()
    scalars: tuple[str, ...] = ()

    def find_scalar(self, key: str) -> str | None:
        for assignment in self.assignments:
            if assignment.key == key and isinstance(assignment.value, str):
                return assignment.value
        return None

    def find_block(self, key: str) -> "ClausewitzBlock | None":
        for assignment in self.assignments:
            if assignment.key == key and isinstance(assignment.value, ClausewitzBlock):
                return assignment.value
        return None


class _TokenStream:
    def __init__(self, tokens: tuple[ClausewitzToken, ...]) -> None:
        self.tokens = tokens
        self.index = 0

    def has_more(self) -> bool:
        return self.index < len(self.tokens)

    def peek(self, offset: int = 0) -> ClausewitzToken | None:
        target = self.index + offset
        if target >= len(self.tokens):
            return None
        return self.tokens[target]

    def consume(self) -> ClausewitzToken:
        token = self.tokens[self.index]
        self.index += 1
        return token


def parse_clausewitz_root_block(raw_text: str) -> ClausewitzBlock:
    tokens = tokenize_clausewitz_script(raw_text)
    stream = _TokenStream(tokens)
    block = _parse_block_contents(stream, stop_at_close_brace=False)
    if stream.has_more():
        unexpected = stream.consume()
        raise ClausewitzParseError(
            f"Unexpected token '{unexpected.lexeme}' at line {unexpected.line_number}."
        )
    return block


def _parse_block_contents(
    stream: _TokenStream,
    stop_at_close_brace: bool,
) -> ClausewitzBlock:
    assignments: list[ClausewitzAssignment] = []
    scalars: list[str] = []
    while stream.has_more():
        current = stream.peek()
        if current is not None and current.kind == ClausewitzTokenKind.CLOSE_BRACE:
            if not stop_at_close_brace:
                raise ClausewitzParseError(
                    f"Unexpected closing brace at line {current.line_number}."
                )
            stream.consume()
            return ClausewitzBlock(tuple(assignments), tuple(scalars))
        _read_statement_into(stream, assignments, scalars)
    if stop_at_close_brace:
        raise ClausewitzParseError("Reached end of file with unclosed '{' block.")
    return ClausewitzBlock(tuple(assignments), tuple(scalars))


def _read_statement_into(
    stream: _TokenStream,
    assignments: list[ClausewitzAssignment],
    scalars: list[str],
) -> None:
    first = stream.peek()
    second = stream.peek(offset=1)
    if (
        first is not None
        and first.kind == ClausewitzTokenKind.LITERAL
        and second is not None
        and second.kind == ClausewitzTokenKind.OPERATOR
    ):
        key_token = stream.consume()
        operator_token = stream.consume()
        value = _read_value(stream)
        assignments.append(
            ClausewitzAssignment(key_token.lexeme, operator_token.lexeme, value)
        )
        return
    value = _read_value(stream)
    if isinstance(value, str):
        scalars.append(value)


def _read_value(stream: _TokenStream) -> ClausewitzValue:
    if not stream.has_more():
        raise ClausewitzParseError("Expected value after operator at end of script.")
    token = stream.consume()
    if token.kind == ClausewitzTokenKind.OPEN_BRACE:
        return _parse_block_contents(stream, stop_at_close_brace=True)
    if token.kind == ClausewitzTokenKind.LITERAL:
        return token.lexeme
    raise ClausewitzParseError(
        f"Expected literal or '{{' at line {token.line_number}, got '{token.lexeme}'."
    )


class CategoryExtractorStrategy(Protocol):
    def extract_batch(self, root: ClausewitzBlock) -> ParsedClausewitzCatalogBatch: ...


class TraitBlockExtractor:
    def extract_batch(self, root: ClausewitzBlock) -> ParsedClausewitzCatalogBatch:
        traits = tuple(
            _build_trait_definition(item.key, item.value)
            for item in root.assignments
            if isinstance(item.value, ClausewitzBlock) and not item.key.startswith("@")
        )
        return ParsedClausewitzCatalogBatch(
            category=ClausewitzImportCategory.TRAITS,
            traits=traits,
        )


def _build_trait_definition(
    identifier: str,
    block: ClausewitzBlock,
) -> TraitDefinition:
    category = _resolve_trait_category(identifier, block)
    opposites_block = block.find_block("opposites")
    opposites = opposites_block.scalars if opposites_block is not None else ()
    display_name = identifier.replace("_", " ").title()
    return TraitDefinition(
        identifier=identifier,
        category=category,
        display_name=display_name,
        opposites=opposites,
    )


def _resolve_trait_category(identifier: str, block: ClausewitzBlock) -> TraitCategory:
    raw_category = (block.find_scalar("category") or "").lower()
    category_map = {
        "personality": TraitCategory.PERSONALITY,
        "education": TraitCategory.EDUCATION,
        "lifestyle": TraitCategory.LIFESTYLE,
        "commander": TraitCategory.COMMANDER,
        "fame": TraitCategory.FAME,
        "physical": TraitCategory.PHYSICAL,
    }
    if raw_category in category_map:
        return category_map[raw_category]
    if block.find_scalar("education") == "yes" or identifier.startswith("education_"):
        return TraitCategory.EDUCATION
    if block.find_scalar("physical") == "yes":
        return TraitCategory.PHYSICAL
    return TraitCategory.PERSONALITY


class CultureBlockExtractor:
    def extract_batch(self, root: ClausewitzBlock) -> ParsedClausewitzCatalogBatch:
        cultures = tuple(
            _build_culture_definition(item.key, item.value)
            for item in root.assignments
            if isinstance(item.value, ClausewitzBlock) and not item.key.startswith("@")
        )
        return ParsedClausewitzCatalogBatch(
            category=ClausewitzImportCategory.CULTURES,
            cultures=cultures,
        )


def _build_culture_definition(
    identifier: str,
    block: ClausewitzBlock,
) -> CultureDefinition:
    raw_heritage = block.find_scalar("heritage") or "custom"
    heritage = raw_heritage.removeprefix("heritage_")
    display_name = identifier.replace("_", " ").title()
    return CultureDefinition(
        identifier=identifier,
        heritage=heritage,
        display_name=display_name,
        aliases=(identifier.lower(),),
    )


class ReligionBlockExtractor:
    def extract_batch(self, root: ClausewitzBlock) -> ParsedClausewitzCatalogBatch:
        religions: list[ReligionDefinition] = []
        for item in root.assignments:
            if not isinstance(item.value, ClausewitzBlock) or item.key.startswith("@"):
                continue
            religions.extend(_extract_faiths_from_religion_block(item.key, item.value))
        return ParsedClausewitzCatalogBatch(
            category=ClausewitzImportCategory.RELIGIONS,
            religions=tuple(religions),
        )


def _extract_faiths_from_religion_block(
    family_key: str,
    block: ClausewitzBlock,
) -> list[ReligionDefinition]:
    faiths_block = block.find_block("faiths")
    if faiths_block is None:
        return [_build_faith_definition(family_key, "custom_religion")]
    return [
        _build_faith_definition(faith.key, family_key)
        for faith in faiths_block.assignments
        if isinstance(faith.value, ClausewitzBlock)
    ]


def _build_faith_definition(faith_id: str, family_id: str) -> ReligionDefinition:
    return ReligionDefinition(
        identifier=faith_id,
        religion_family=family_id,
        display_name=faith_id.replace("_", " ").title(),
        aliases=(faith_id.lower(),),
    )


class DnaDataBlockExtractor:
    def extract_batch(self, root: ClausewitzBlock) -> ParsedClausewitzCatalogBatch:
        genes_by_id: dict[str, GeneDefinition] = {}
        for gene_assignment in _collect_gene_assignments(root):
            gene_definition = _build_gene_from_assignment(gene_assignment)
            if gene_definition is not None:
                genes_by_id[gene_definition.identifier] = gene_definition
        return ParsedClausewitzCatalogBatch(
            category=ClausewitzImportCategory.DNA_DATA,
            genes=tuple(genes_by_id.values()),
        )


def _collect_gene_assignments(root: ClausewitzBlock) -> list[ClausewitzAssignment]:
    direct_genes = root.find_block("genes")
    if direct_genes is not None:
        return list(direct_genes.assignments)
    collected: list[ClausewitzAssignment] = []
    for entry in root.assignments:
        if not isinstance(entry.value, ClausewitzBlock):
            continue
        portrait_info = entry.value.find_block("portrait_info") or entry.value
        nested_genes = portrait_info.find_block("genes")
        if nested_genes is not None:
            collected.extend(nested_genes.assignments)
    return collected


def _build_gene_from_assignment(item: ClausewitzAssignment) -> GeneDefinition | None:
    if not isinstance(item.value, ClausewitzBlock):
        return None
    scalars = item.value.scalars
    if len(scalars) == 4 and all(token.isdigit() for token in scalars):
        return GeneDefinition(item.key, GeneCategory.COLOR, item.key, item.key)
    if len(scalars) >= 2:
        template = scalars[0]
        category = (
            GeneCategory.MORPH
            if template.endswith(("_neg", "_pos"))
            else GeneCategory.ACCESSORY
        )
        neg_template, pos_template = _derive_template_pair(template)
        return GeneDefinition(item.key, category, neg_template, pos_template)
    return None


def _derive_template_pair(template: str) -> tuple[str, str]:
    if template.endswith("_neg"):
        stem = template.removesuffix("_neg")
        return (f"{stem}_neg", f"{stem}_pos")
    if template.endswith("_pos"):
        stem = template.removesuffix("_pos")
        return (f"{stem}_neg", f"{stem}_pos")
    return (template, template)


class ClausewitzCatalogParser:
    def __init__(
        self,
        strategies: dict[ClausewitzImportCategory, CategoryExtractorStrategy] | None = None,
    ) -> None:
        self._strategies: dict[ClausewitzImportCategory, CategoryExtractorStrategy] = (
            strategies
            or {
                ClausewitzImportCategory.TRAITS: TraitBlockExtractor(),
                ClausewitzImportCategory.CULTURES: CultureBlockExtractor(),
                ClausewitzImportCategory.RELIGIONS: ReligionBlockExtractor(),
                ClausewitzImportCategory.DNA_DATA: DnaDataBlockExtractor(),
            }
        )

    def parse_catalog_content(
        self,
        category: ClausewitzImportCategory,
        raw_text: str,
    ) -> ParsedClausewitzCatalogBatch:
        if not raw_text.strip():
            raise ClausewitzParseError("Clausewitz script file cannot be empty.")
        root_block = parse_clausewitz_root_block(raw_text)
        extractor = self._strategies[category]
        return extractor.extract_batch(root_block)
