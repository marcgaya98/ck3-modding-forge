from dataclasses import dataclass
import re
from urllib.parse import parse_qs, unquote, urlparse
from app.domain.errors import DomainValidationError

WIKIPEDIA_HOST_PATTERN = re.compile(r"^([a-z]{2,3})(?:\.m)?\.wikipedia\.org$")


@dataclass(frozen=True)
class ParsedWikipediaUrl:
    language_code: str
    page_slug: str
    canonical_url: str


def parse_wikipedia_article_url(raw_url: str) -> ParsedWikipediaUrl:
    trimmed_url = raw_url.strip()
    if not trimmed_url:
        raise DomainValidationError("Wikipedia URL cannot be empty.")
    parsed = urlparse(trimmed_url)
    if parsed.scheme not in {"http", "https"}:
        raise DomainValidationError("Wikipedia URL must start with http:// or https://.")
    language_code = _extract_language_code(parsed.hostname or "")
    page_slug = _extract_article_slug(parsed.path, parsed.query)
    canonical_url = f"https://{language_code}.wikipedia.org/wiki/{page_slug}"
    return ParsedWikipediaUrl(
        language_code=language_code,
        page_slug=page_slug,
        canonical_url=canonical_url,
    )


def _extract_language_code(hostname: str) -> str:
    match = WIKIPEDIA_HOST_PATTERN.match(hostname.lower())
    if match is None:
        raise DomainValidationError(
            "URL must belong to an official *.wikipedia.org domain."
        )
    return match.group(1)


def _extract_article_slug(path: str, query_string: str) -> str:
    if path.startswith("/wiki/"):
        raw_slug = unquote(path.removeprefix("/wiki/")).strip("/")
    else:
        title_values = parse_qs(query_string).get("title", [])
        raw_slug = unquote(title_values[0]).strip() if title_values else ""
    cleaned_slug = raw_slug.split("#")[0].strip()
    if not cleaned_slug or ":" in cleaned_slug:
        raise DomainValidationError(
            "Wikipedia URL must point to a main encyclopedia article."
        )
    return cleaned_slug.replace(" ", "_")
