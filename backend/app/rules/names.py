import re
import unicodedata

# Curated equivalence groups. Variants are flagged for officer review, never silently accepted.
NAME_VARIANTS = (
    ("fatima", "fatma", "فاطمة"),
    ("benali", "ben ali", "بن علي"),
    ("mohamed", "mohammed", "mouhamed", "محمد"),
    ("ahmed", "ahmad", "أحمد", "احمد"),
    ("abdelkader", "abd el kader", "عبد القادر"),
)


def normalize_name(value: str | None) -> str:
    if not value:
        return ""
    value = unicodedata.normalize("NFKD", value.strip().casefold())
    value = "".join(char for char in value if not unicodedata.combining(char))
    value = re.sub(r"[^\w\s]", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def _canonicalize_known_variants(value: str) -> str:
    normalized = normalize_name(value)
    for group in NAME_VARIANTS:
        canonical = normalize_name(group[0])
        for variant in sorted(group[1:], key=len, reverse=True):
            alias = normalize_name(variant)
            normalized = re.sub(
                rf"(?<!\w){re.escape(alias)}(?!\w)", canonical, normalized
            )
    return normalized


def compare_names(
    document_name: str | None,
    citizen_name_latin: str | None = None,
    citizen_name_arabic: str | None = None,
) -> str | None:
    """Return None for exact normalized match, otherwise a contract reason code."""
    document = normalize_name(document_name)
    candidates = [
        normalize_name(name)
        for name in (citizen_name_latin, citizen_name_arabic)
        if normalize_name(name)
    ]
    if not document or not candidates:
        return None
    document_tokens = frozenset(document.split())
    if any(document_tokens == frozenset(candidate.split()) for candidate in candidates):
        return None
    canonical_tokens = frozenset(_canonicalize_known_variants(document).split())
    if any(
        canonical_tokens == frozenset(_canonicalize_known_variants(candidate).split())
        for candidate in candidates
    ):
        return "name_variant"
    return "name_mismatch"
