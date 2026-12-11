import re
from datetime import date


def normalize_digits(value: str) -> str:
    arabic_digits = "٠١٢٣٤٥٦٧٨٩"
    western_digits = "0123456789"

    return value.translate(
        str.maketrans(arabic_digits, western_digits)
    )

MONTHS = {
    "جانفي": 1,
    "فيفري": 2,
    "مارس": 3,
    "أفريل": 4,
    "ماي": 5,
    "جوان": 6,
    "جويلية": 7,
    "أوت": 8,
    "سبتمبر": 9,
    "أكتوبر": 10,
    "نوفمبر": 11,
    "ديسمبر": 12,
    "janvier": 1,
    "février": 2,
    "mars": 3,
    "avril": 4,
    "mai": 5,
    "juin": 6,
    "juillet": 7,
    "août": 8,
    "septembre": 9,
    "octobre": 10,
    "novembre": 11,
    "décembre": 12,
    "اوت": 8,
    "اكتوبر": 10,
    "افريل": 4,
}

def parse_date(value: str | None) -> date | None:
    if not value:
        return None

    value = normalize_digits(value.strip())
    value = value.replace("،", " ")
    value = re.sub(r"\s+", " ", value)
    value = value.lower()

    for month_name, month_number in MONTHS.items():
        if month_name in value:
            value = value.replace(month_name, str(month_number))
            break

    parts = re.split(r"[/\-. ]+", value)
    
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