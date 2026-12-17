from dataclasses import dataclass
import re
from bs4 import BeautifulSoup, Tag
from app.domain.character.models import HistoricalDate, WikipediaBiography
from app.infrastructure.wikipedia.date_parser import parse_historical_date_text
from app.infrastructure.wikipedia.url_parser import ParsedWikipediaUrl

CITATION_BRACKET_PATTERN = re.compile(r"\[[^\]]+\]")
WHITESPACE_PATTERN = re.compile(r"\s+")
MAX_BIOGRAPHY_PARAGRAPHS = 4
MIN_PARAGRAPH_LENGTH = 45

BIRTH_LABELS = ("naixement", "nacimiento", "born", "naissance", "nascita", "geburt")
DEATH_LABELS = ("defunció", "mort", "fallecimiento", "died", "décès", "morte", "tod")
DYNASTY_LABELS = ("dinastia", "dinastía", "casa", "house", "dynasty", "maison", "casal")
RELIGION_LABELS = ("religió", "religión", "religion", "fe", "confessió")
CULTURE_LABELS = ("cultura", "culture", "nacionalitat", "corona", "origen")
FATHER_LABELS = ("pare", "padre", "father", "père")
MOTHER_LABELS = ("mare", "madre", "mother", "mère")
SPOUSE_LABELS = (
    "cònjuge",
    "cónyuge",
    "cònjuges",
    "parella",
    "spouse",
    "spouses",
    "conjoint",
)
FEMALE_BIO_PATTERNS = (
    "fou una ", "va ser una ", "fue una ", "was queen", "was empress",
    "was a noblewoman", "was duchess", "was countess", "reina ", "comtessa ",
    "emperadriu ", "princesa ", "infanta ",
)


@dataclass(frozen=True)
class _DateFieldSelector:
    microformat_class: str
    labels: tuple[str, ...]


BIRTH_SELECTOR = _DateFieldSelector("bday", BIRTH_LABELS)
DEATH_SELECTOR = _DateFieldSelector("dday", DEATH_LABELS)


@dataclass(frozen=True)
class RawWikipediaPagePayload:
    parsed_url: ParsedWikipediaUrl
    display_title: str
    html_body: str


def extract_biography_from_html(payload: RawWikipediaPagePayload) -> WikipediaBiography:
    soup = BeautifulSoup(payload.html_body, "html.parser")
    infobox = _find_infobox_table(soup)
    infobox_fields = _extract_infobox_rows(infobox) if infobox else {}
    paragraphs = _extract_lead_paragraphs(soup)
    birth_date = _extract_date_from_infobox(infobox, infobox_fields, BIRTH_SELECTOR)
    death_date = _extract_date_from_infobox(infobox, infobox_fields, DEATH_SELECTOR)
    return WikipediaBiography(
        source_url=payload.parsed_url.canonical_url,
        language_code=payload.parsed_url.language_code,
        full_title=_clean_plain_text(payload.display_title),
        summary_paragraphs=paragraphs,
        infobox_fields=infobox_fields,
        birth_date=birth_date,
        death_date=death_date,
        dynasty_hint=_lookup_field_by_labels(infobox_fields, DYNASTY_LABELS),
        religion_hint=_lookup_field_by_labels(infobox_fields, RELIGION_LABELS),
        culture_hint=_resolve_culture_hint(infobox_fields, paragraphs),
        father_name=_lookup_field_by_labels(infobox_fields, FATHER_LABELS),
        mother_name=_lookup_field_by_labels(infobox_fields, MOTHER_LABELS),
        spouse_names=_split_spouse_names(_lookup_field_by_labels(infobox_fields, SPOUSE_LABELS)),
        portrait_image_url=_extract_infobox_image_url(infobox),
        is_female_hint=_detect_female_hint(paragraphs),
    )


def _find_infobox_table(soup: BeautifulSoup) -> Tag | None:
    for table in soup.find_all("table"):
        classes = " ".join(table.get("class", [])).lower()
        if "infobox" in classes or "vcard" in classes:
            return table
    return None


def _extract_infobox_rows(infobox: Tag) -> dict[str, str]:
    extracted: dict[str, str] = {}
    for row in infobox.find_all("tr"):
        header = row.find("th")
        cell = row.find("td")
        if header is None or cell is None:
            continue
        key = _clean_plain_text(header.get_text(" ", strip=True)).lower().rstrip(":")
        value = _clean_plain_text(cell.get_text(" ", strip=True))
        if key and value:
            extracted[key] = value
    return extracted


def _extract_date_from_infobox(
    infobox: Tag | None,
    fields: dict[str, str],
    selector: _DateFieldSelector,
) -> HistoricalDate | None:
    if infobox is not None:
        micro_span = infobox.find("span", class_=selector.microformat_class)
        if micro_span is not None:
            parsed = parse_historical_date_text(micro_span.get_text(strip=True))
            if parsed is not None:
                return parsed
    raw_value = _lookup_field_by_labels(fields, selector.labels)
    return parse_historical_date_text(raw_value) if raw_value else None


def _lookup_field_by_labels(
    fields: dict[str, str],
    candidate_labels: tuple[str, ...],
) -> str | None:
    for key, value in fields.items():
        if any(_matches_field_label(key, label) for label in candidate_labels):
            return value
    return None


def _matches_field_label(field_key: str, label: str) -> bool:
    if field_key == label:
        return True
    separators = (" ", "/", "(", ":")
    return any(field_key.startswith(f"{label}{sep}") for sep in separators)


def _extract_lead_paragraphs(soup: BeautifulSoup) -> tuple[str, ...]:
    paragraphs: list[str] = []
    for paragraph_tag in soup.find_all("p"):
        if paragraph_tag.find_parent("table") is not None:
            continue
        cleaned = _clean_plain_text(paragraph_tag.get_text(" ", strip=True))
        if len(cleaned) >= MIN_PARAGRAPH_LENGTH:
            paragraphs.append(cleaned)
        if len(paragraphs) >= MAX_BIOGRAPHY_PARAGRAPHS:
            break
    return tuple(paragraphs)


def _extract_infobox_image_url(infobox: Tag | None) -> str | None:
    if infobox is None:
        return None
    image_tag = infobox.find("img")
    if image_tag is None:
        return None
    raw_source = str(image_tag.get("src") or "").strip()
    if raw_source.startswith("//"):
        return f"https:{raw_source}"
    return raw_source if raw_source.startswith("http") else None


def _resolve_culture_hint(
    infobox_fields: dict[str, str],
    paragraphs: tuple[str, ...],
) -> str | None:
    direct = _lookup_field_by_labels(infobox_fields, CULTURE_LABELS)
    if direct:
        return direct
    birth_place = _lookup_field_by_labels(infobox_fields, BIRTH_LABELS) or ""
    lead_text = paragraphs[0] if paragraphs else ""
    combined = f"{birth_place} {lead_text}".strip()
    return combined[:240] if combined else None


def _split_spouse_names(raw_spouses: str | None) -> tuple[str, ...]:
    if not raw_spouses:
        return ()
    parts = re.split(r"[;\n•]|(?:\(\d{3,4}[^)]*\))", raw_spouses)
    cleaned = [part.strip(" ,-") for part in parts if len(part.strip(" ,-")) > 2]
    return tuple(cleaned[:4])


def _detect_female_hint(paragraphs: tuple[str, ...]) -> bool:
    if not paragraphs:
        return False
    first_paragraph = paragraphs[0].lower()
    return any(pattern in first_paragraph for pattern in FEMALE_BIO_PATTERNS)


def _clean_plain_text(raw_value: str) -> str:
    without_html_tags = BeautifulSoup(raw_value, "html.parser").get_text(" ", strip=True)
    without_citations = CITATION_BRACKET_PATTERN.sub("", without_html_tags)
    return WHITESPACE_PATTERN.sub(" ", without_citations).strip()
