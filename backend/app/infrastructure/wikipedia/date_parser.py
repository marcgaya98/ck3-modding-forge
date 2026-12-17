import re
from app.domain.character.models import HistoricalDate

ISO_DATE_PATTERN = re.compile(r"\b(\d{3,4})-(\d{1,2})-(\d{1,2})\b")
DAY_MONTH_YEAR_PATTERN = re.compile(
    r"\b(\d{1,2})\s*(?:de\s+|d['’]\s*)?([a-zà-ÿ]+)\s*(?:de\s+|del\s+)?(\d{3,4})\b",
    re.IGNORECASE,
)
MONTH_DAY_YEAR_PATTERN = re.compile(
    r"\b([a-zà-ÿ]+)\s+(\d{1,2}),?\s+(\d{3,4})\b",
    re.IGNORECASE,
)
YEAR_ONLY_PATTERN = re.compile(r"\b([1-9]\d{2,3})\b")

MULTILINGUAL_MONTH_MAP: dict[str, int] = {
    "gener": 1, "enero": 1, "january": 1, "janvier": 1, "gennaio": 1,
    "febrer": 2, "febrero": 2, "february": 2, "février": 2, "fevrier": 2, "febbraio": 2,
    "març": 3, "marc": 3, "marzo": 3, "march": 3, "mars": 3,
    "abril": 4, "april": 4, "avril": 4, "aprile": 4,
    "maig": 5, "mayo": 5, "may": 5, "mai": 5, "maggio": 5,
    "juny": 6, "junio": 6, "june": 6, "juin": 6, "giugno": 6,
    "juliol": 7, "julio": 7, "july": 7, "juillet": 7, "luglio": 7,
    "agost": 8, "agosto": 8, "august": 8, "août": 8, "aout": 8,
    "setembre": 9, "septiembre": 9, "september": 9, "septembre": 9, "settembre": 9,
    "octubre": 10, "october": 10, "octobre": 10, "ottobre": 10,
    "novembre": 11, "noviembre": 11, "november": 11,
    "desembre": 12, "diciembre": 12, "december": 12, "décembre": 12, "decembre": 12, "dicembre": 12,
}


def parse_historical_date_text(raw_text: str) -> HistoricalDate | None:
    if not raw_text or _is_before_common_era(raw_text):
        return None
    for parser_fn in (
        _try_parse_iso_date,
        _try_parse_day_month_year,
        _try_parse_month_day_year,
        _try_parse_year_only,
    ):
        parsed_date = parser_fn(raw_text)
        if parsed_date is not None:
            return parsed_date
    return None


def _is_before_common_era(raw_text: str) -> bool:
    lowered = raw_text.lower()
    bce_markers = ("a.c.", "ac ", " aC", "bc", "bce", "av. j.-c")
    return any(marker.lower() in lowered for marker in bce_markers)


def _try_parse_iso_date(raw_text: str) -> HistoricalDate | None:
    match = ISO_DATE_PATTERN.search(raw_text)
    if match is None:
        return None
    return _build_safe_date(
        year=int(match.group(1)),
        month=int(match.group(2)),
        day=int(match.group(3)),
    )


def _try_parse_day_month_year(raw_text: str) -> HistoricalDate | None:
    for match in DAY_MONTH_YEAR_PATTERN.finditer(raw_text):
        month_number = MULTILINGUAL_MONTH_MAP.get(match.group(2).lower())
        if month_number is not None:
            return _build_safe_date(
                year=int(match.group(3)),
                month=month_number,
                day=int(match.group(1)),
            )
    return None


def _try_parse_month_day_year(raw_text: str) -> HistoricalDate | None:
    for match in MONTH_DAY_YEAR_PATTERN.finditer(raw_text):
        month_number = MULTILINGUAL_MONTH_MAP.get(match.group(1).lower())
        if month_number is not None:
            return _build_safe_date(
                year=int(match.group(3)),
                month=month_number,
                day=int(match.group(2)),
            )
    return None


def _try_parse_year_only(raw_text: str) -> HistoricalDate | None:
    match = YEAR_ONLY_PATTERN.search(raw_text)
    if match is None:
        return None
    return _build_safe_date(year=int(match.group(1)), month=1, day=1)


def _build_safe_date(year: int, month: int, day: int) -> HistoricalDate | None:
    if not (1 <= year <= 2500 and 1 <= month <= 12 and 1 <= day <= 31):
        return None
    return HistoricalDate(year=year, month=month, day=day)
