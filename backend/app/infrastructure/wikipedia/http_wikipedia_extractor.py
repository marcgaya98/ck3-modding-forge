import httpx
from app.domain.character.models import WikipediaBiography
from app.domain.errors import ExternalServiceError, ResourceNotFoundError
from app.infrastructure.wikipedia.infobox_extractor import (
    RawWikipediaPagePayload,
    extract_biography_from_html,
)
from app.infrastructure.wikipedia.url_parser import (
    ParsedWikipediaUrl,
    parse_wikipedia_article_url,
)

WIKIMEDIA_USER_AGENT = (
    "CK3ModdingForge/0.1 (https://localhost; educational modding tool) httpx"
)
HTTP_TIMEOUT_SECONDS = 15.0


class HttpWikipediaExtractor:
    def __init__(self, http_client: httpx.AsyncClient | None = None) -> None:
        self._injected_client = http_client

    async def fetch_biography(self, wikipedia_url: str) -> WikipediaBiography:
        parsed_url = parse_wikipedia_article_url(wikipedia_url)
        page_payload = await self._request_parsed_article(parsed_url)
        return extract_biography_from_html(page_payload)

    async def _request_parsed_article(
        self,
        parsed_url: ParsedWikipediaUrl,
    ) -> RawWikipediaPagePayload:
        api_endpoint = f"https://{parsed_url.language_code}.wikipedia.org/w/api.php"
        query_params = {
            "action": "parse",
            "page": parsed_url.page_slug,
            "prop": "text|displaytitle",
            "redirects": "1",
            "format": "json",
        }
        json_payload = await self._perform_get_json(api_endpoint, query_params)
        return _build_page_payload(parsed_url, json_payload)

    async def _perform_get_json(
        self,
        endpoint: str,
        query_params: dict[str, str],
    ) -> dict[str, object]:
        headers = {"User-Agent": WIKIMEDIA_USER_AGENT}
        try:
            if self._injected_client is not None:
                response = await self._injected_client.get(
                    endpoint, params=query_params, headers=headers
                )
            else:
                async with httpx.AsyncClient(timeout=HTTP_TIMEOUT_SECONDS) as client:
                    response = await client.get(
                        endpoint, params=query_params, headers=headers
                    )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as exc:
            raise ExternalServiceError(
                f"Failed to retrieve Wikipedia article from Wikimedia API: {exc}"
            ) from exc


def _build_page_payload(
    parsed_url: ParsedWikipediaUrl,
    json_payload: dict[str, object],
) -> RawWikipediaPagePayload:
    if "error" in json_payload:
        raise ResourceNotFoundError(
            f"Wikipedia article '{parsed_url.page_slug}' was not found on {parsed_url.language_code}.wikipedia.org."
        )
    parse_section = json_payload.get("parse")
    if not isinstance(parse_section, dict):
        raise ExternalServiceError("Unexpected response format from MediaWiki Parse API.")
    display_title = str(parse_section.get("displaytitle") or parsed_url.page_slug)
    text_container = parse_section.get("text")
    html_body = (
        str(text_container.get("*", ""))
        if isinstance(text_container, dict)
        else str(text_container or "")
    )
    return RawWikipediaPagePayload(
        parsed_url=parsed_url,
        display_title=display_title,
        html_body=html_body,
    )
