from app.rules.privacy import mask_sensitive_fields


def test_masks_long_digit_sequences():
    result = mask_sensitive_fields(
        [
            {"key": "phone", "value": "0123456789"},
            {"key": "issue_date", "value": "15/03/2026"},
        ]
    )
    assert result[0]["value"] == "[REDACTED]"
    assert result[1]["value"] == "15/03/2026"


def test_masks_sensitive_identifier_fields_even_with_separators():
    result = mask_sensitive_fields(
        [
            {"key": "national_id_number", "value": "1234 5678 9012"},
            {"key": "NIN", "value": "123456789012345678"},
        ]
    )
    assert all(item["value"] == "[REDACTED]" for item in result)
