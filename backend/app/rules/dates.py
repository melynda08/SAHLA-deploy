import re
import unicodedata
from datetime import date


def normalize_digits(value: str) -> str:
    """Convert Arabic-Indic and Persian digits to Western digits."""
    return value.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789"))


def _fold_text(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold())
    return "".join(char for char in value if not unicodedata.combining(char))


# Common Algerian/French forms, accent-free spellings, and frequent OCR typos.
MONTHS = {
    "janvier": 1,
    "javier": 1,
    "janvuer": 1,
    "janv": 1,
    "fevrier": 2,
    "fervrier": 2,
    "fevr": 2,
    "mars": 3,
    "avril": 4,
    "avr": 4,
    "mai": 5,
    "juin": 6,
    "juillet": 7,
    "juil": 7,
    "aout": 8,
    "aou": 8,
    "septembre": 9,
    "sept": 9,
    "octobre": 10,
    "oct": 10,
    "novembre": 11,
    "nov": 11,
    "decembre": 12,
    "dec": 12,
    "جانفي": 1,
    "فيفري": 2,
    "مارس": 3,
    "افريل": 4,
    "أفريل": 4,
    "ماي": 5,
    "جوان": 6,
    "جويلية": 7,
    "اوت": 8,
    "أوت": 8,
    "سبتمبر": 9,
    "اكتوبر": 10,
    "أكتوبر": 10,
    "نوفمبر": 11,
    "ديسمبر": 12,
}
_MONTH_PATTERN = re.compile(
    r"(?<![\w])(" + "|".join(sorted(map(re.escape, MONTHS), key=len, reverse=True)) + r")(?![\w])",
    flags=re.IGNORECASE,
)


def parse_date(value: str | None) -> date | None:
    """Parse supported French/Algerian date forms; return None instead of guessing."""
    if not value or not value.strip():
        return None
    text = normalize_digits(value.strip()).replace("،", " ")
    text = _fold_text(text)
    text = re.sub(r"\b(?:le|du|date\s+du)\b", " ", text)
    text = re.sub(r"\b1er\b", "1", text)
    text = re.sub(r"\s+", " ", text).strip(" ,;:")

    text = _MONTH_PATTERN.sub(lambda match: str(MONTHS[match.group(1).lower()]), text)
    parts = re.split(r"[/\-.\s]+", text.strip())
    if len(parts) != 3:
        return None
    try:
        day, month, year = map(int, parts)
    except ValueError:
        return None
    if year < 100:
        year += 2000 if year <= 49 else 1900
    try:
        return date(year, month, day)
    except ValueError:
        return None


def parse_issue_date(value: str | None, *, today: date | None = None) -> date | None:
    """Parse an issue date, rejecting future dates as required by the backend spec."""
    parsed = parse_date(value)
    if parsed is None:
        return None
    return None if parsed > (today or date.today()) else parsed
