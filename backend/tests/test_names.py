import pytest

from app.rules.names import compare_names, normalize_name


def test_normalize_name():
    assert normalize_name("  FATIMA   BEN ALI ") == "fatima ben ali"
    assert normalize_name("Fatíma-Ben Ali") == "fatima ben ali"


@pytest.mark.parametrize(
    ("document", "citizen"),
    [
        ("Fatma Benali", "Fatima Ben Ali"),
        ("Mohammed Benali", "Mohamed Benali"),
        ("فاطمة بن علي", "Fatima Ben Ali"),
    ],
)
def test_known_variants_are_flagged(document, citizen):
    assert compare_names(document, citizen_name_latin=citizen) == "name_variant"


def test_exact_normalized_name_has_no_reason():
    assert compare_names("FATIMA-BEN ALI", citizen_name_latin="Fatima Ben Ali") is None


def test_different_names_are_mismatch():
    assert (
        compare_names("Fatima Benali", citizen_name_latin="Amina Kaci")
        == "name_mismatch"
    )


def test_missing_names_do_not_create_false_mismatch():
    assert compare_names(None, citizen_name_latin="Fatima Benali") is None


def test_name_token_order_is_ignored():
    assert compare_names("Ben Ali Fatima", citizen_name_latin="Fatima Ben Ali") is None


def test_variant_tokens_are_flagged_when_order_changes():
    assert (
        compare_names("Benali Fatma", citizen_name_latin="Fatima Ben Ali")
        == "name_variant"
    )
