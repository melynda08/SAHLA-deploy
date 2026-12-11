from datetime import date

from backend.rules.dates import parse_date


def test_standard_date():
    assert parse_date("15/03/2026") == date(2026, 3, 15)


def test_dash_separator():
    assert parse_date("15-03-2026") == date(2026, 3, 15)


def test_dot_separator():
    assert parse_date("15.03.2026") == date(2026, 3, 15)


def test_arabic_indic_digits():
    assert parse_date("١٥/٠٣/٢٠٢٦") == date(2026, 3, 15)


def test_algerian_month_name():
    assert parse_date("15 جانفي 2026") == date(2026, 1, 15)


def test_invalid_february_date():
    assert parse_date("31/02/2026") is None

def test_invalid_february_date_2():
    assert parse_date("30/02/2026") is None
    
def test_partial_date():
    assert parse_date("03/2026") is None

def test_missing_date():
    assert parse_date(None) is None

def test_french_month_name():
    assert parse_date("15 janvier 2026") == date(2026, 1, 15)

def test_arabic_date():
    assert parse_date("١٥ جانفي ٢٠٢٦") == date(2026, 1, 15)

def test_arabic_month_without_hamza():
    assert parse_date("15 اوت 2026") == date(2026, 8, 15)

def test_april_without_hamza():
    assert parse_date("15 افريل 2026") == date(2026, 4, 15)