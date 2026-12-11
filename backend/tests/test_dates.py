from datetime import date

import pytest
from app.rules.dates import parse_date, parse_issue_date


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("15/03/2026", date(2026, 3, 15)),
        ("15-03-2026", date(2026, 3, 15)),
        ("15.03.2026", date(2026, 3, 15)),
        ("١٥/٠٣/٢٠٢٦", date(2026, 3, 15)),
        ("۱۵/۰۳/۲۰۲۶", date(2026, 3, 15)),
        ("15 جانفي 2026", date(2026, 1, 15)),
        ("15 janvier 2026", date(2026, 1, 15)),
        ("15 fevrier 2026", date(2026, 2, 15)),
        ("15 février 2026", date(2026, 2, 15)),
        ("15 août 2026", date(2026, 8, 15)),
        ("le 15 mars 2025", date(2025, 3, 15)),
        ("15 fervrier 2026", date(2026, 2, 15)),
        ("le 15 janvier 2025", date(2025, 1, 15)),
        ("1er janvier 2025", date(2025, 1, 1)),
        ("le 15 janvuer 2025", date(2025, 1, 15)),
        ("15 javier 2025", date(2025, 1, 15)),
        ("15 aout 2026", date(2026, 8, 15)),
        ("15 اوت 2026", date(2026, 8, 15)),
        ("15 أوت 2026", date(2026, 8, 15)),
        ("15 أفريل 2026", date(2026, 4, 15)),
        ("15 أكتوبر 2026", date(2026, 10, 15)),
        ("١٥ جانفي ٢٠٢٦", date(2026, 1, 15)),
    ],
)
def test_supported_date_formats(raw, expected):
    assert parse_date(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [
        None,
        "",
        "   ",
        "03/2026",
        "31/02/2026",
        "30/02/2026",
        "15/13/2026",
        "15 foo 2026",
        "2026-03-15",
        "1er janvier",
        "15 janvier 2026 extra",
    ],
)
def test_invalid_or_ambiguous_dates_return_none(raw):
    assert parse_date(raw) is None


def test_two_digit_year_policy():
    assert parse_date("15/03/49") == date(2049, 3, 15)
    assert parse_date("15/03/50") == date(1950, 3, 15)


def test_future_issue_date_is_rejected():
    assert parse_issue_date("02/01/2027", today=date(2026, 12, 11)) is None


def test_today_issue_date_is_valid():
    assert parse_issue_date("11/12/2026", today=date(2026, 12, 11)) == date(2026, 12, 11)
