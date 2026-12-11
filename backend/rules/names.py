import re
import unicodedata

def normalize_name(value: str | None) -> str:
    if not value:
        return ""

    value = value.strip().lower()
    value = unicodedata.normalize("NFKD", value)
    value = "".join(
        char for char in value
        if not unicodedata.combining(char)
    )
    value = re.sub(r"[^\w\s]", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    
    return value