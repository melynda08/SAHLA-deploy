import re

SENSITIVE_FIELD_KEYS = {
    "nin",
    "national_id",
    "national_id_number",
    "id_number",
    "identity_number",
    "social_security_number",
}


def mask_sensitive_fields(fields: list[dict[str, str]]) -> list[dict[str, str]]:
    """Mask ID-like fields and long digit sequences before any extraction is persisted."""
    masked: list[dict[str, str]] = []
    for field in fields:
        key = field.get("key", "")
        value = field.get("value", "")
        normalized_key = re.sub(r"[^a-z0-9]+", "_", key.casefold()).strip("_")
        if normalized_key in SENSITIVE_FIELD_KEYS:
            safe_value = "[REDACTED]"
        else:
            safe_value = re.sub(r"(?<!\d)\d{8,}(?!\d)", "[REDACTED]", value)
        masked.append({"key": key, "value": safe_value})
    return masked
