import httpx
import pytest
from app.domain.character.models import HistoricalDate
from app.domain.errors import DomainValidationError, ResourceNotFoundError
from app.infrastructure.wikipedia.date_parser import parse_historical_date_text
from app.infrastructure.wikipedia.http_wikipedia_extractor import HttpWikipediaExtractor
from app.infrastructure.wikipedia.url_parser import parse_wikipedia_article_url

JAUME_I_SAMPLE_HTML = """
<div class="mw-parser-output">
  <table class="infobox vcard">
    <tr><td colspan="2"><img src="//upload.wikimedia.org/jaume_i.jpg" /></td></tr>
    <tr><th>Naixement</th><td><span class="bday">1208-02-02</span> 2 de febrer de 1208, Montpeller</td></tr>
    <tr><th>Defunció</th><td>27 de juliol del 1276, Alzira</td></tr>
    <tr><th>Dinastia</th><td>Casal de Barcelona</td></tr>
    <tr><th>Religió</th><td>Catolicisme</td></tr>
    <tr><th>Parella</th><td>Teresa Gil de Vidaure</td></tr>
    <tr><th>Pare</th><td>Pere el Catòlic</td></tr>
    <tr><th>Mare</th><td>Maria de Montpeller</td></tr>
    <tr><th>Cònjuge</th><td>Elionor de Castella; Violant d'Hongria</td></tr>
  </table>
  <p><b>Jaume I el Conqueridor</b> (Montpeller, 2 de febrer de 1208 - Alzira, 27 de juliol de 1276)[1] fou rei d'Aragó, de Mallorques i de València, i comte de Barcelona.</p>
  <p>Va liderar la conquesta militar de Mallorca i del Regne de València, impulsant els Furs i la crònica del Llibre dels Fets.[2]</p>
</div>
"""


def test_parse_wikipedia_url_handles_multilingual_and_mobile_domains() -> None:
    parsed = parse_wikipedia_article_url(
        "https://ca.m.wikipedia.org/wiki/Jaume_I_el_Conqueridor#Biografia"
    )
    assert parsed.language_code == "ca"
    assert parsed.page_slug == "Jaume_I_el_Conqueridor"
    assert parsed.canonical_url == "https://ca.wikipedia.org/wiki/Jaume_I_el_Conqueridor"

    with pytest.raises(DomainValidationError):
        parse_wikipedia_article_url("https://example.com/wiki/Jaume_I")

    with pytest.raises(DomainValidationError):
        parse_wikipedia_article_url("https://ca.wikipedia.org/wiki/Especial:Cerca")


def test_parse_multilingual_historical_dates() -> None:
    assert parse_historical_date_text("2 de febrer de 1208") == HistoricalDate(1208, 2, 2)
    assert parse_historical_date_text("27 de juliol del 1276") == HistoricalDate(1276, 7, 27)
    assert parse_historical_date_text("February 2, 1208") == HistoricalDate(1208, 2, 2)
    assert parse_historical_date_text("c. 1094") == HistoricalDate(1094, 1, 1)
    assert parse_historical_date_text("100 aC") is None


async def test_http_wikipedia_extractor_parses_infobox_and_paragraphs() -> None:
    def mock_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            status_code=200,
            json={
                "parse": {
                    "displaytitle": "Jaume I el Conqueridor",
                    "text": {"*": JAUME_I_SAMPLE_HTML},
                }
            },
        )

    transport = httpx.MockTransport(mock_handler)
    async with httpx.AsyncClient(transport=transport) as client:
        extractor = HttpWikipediaExtractor(http_client=client)
        biography = await extractor.fetch_biography(
            "https://ca.wikipedia.org/wiki/Jaume_I_el_Conqueridor"
        )

    assert biography.full_title == "Jaume I el Conqueridor"
    assert biography.birth_date == HistoricalDate(1208, 2, 2)
    assert biography.death_date == HistoricalDate(1276, 7, 27)
    assert biography.dynasty_hint == "Casal de Barcelona"
    assert biography.religion_hint == "Catolicisme"
    assert biography.father_name == "Pere el Catòlic"
    assert biography.mother_name == "Maria de Montpeller"
    assert biography.portrait_image_url == "https://upload.wikimedia.org/jaume_i.jpg"
    assert "[1]" not in biography.summary_paragraphs[0]


async def test_http_wikipedia_extractor_raises_not_found_on_missing_page() -> None:
    def missing_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            status_code=200,
            json={"error": {"code": "missingtitle", "info": "Page does not exist"}},
        )

    transport = httpx.MockTransport(missing_handler)
    async with httpx.AsyncClient(transport=transport) as client:
        extractor = HttpWikipediaExtractor(http_client=client)
        with pytest.raises(ResourceNotFoundError):
            await extractor.fetch_biography(
                "https://ca.wikipedia.org/wiki/Personatge_Inexistent_999"
            )
