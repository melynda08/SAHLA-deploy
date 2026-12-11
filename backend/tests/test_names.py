from backend.rules.names import normalize_name


def test_lowercase_and_spaces():
    assert normalize_name("  FATIMA   BEN ALI ") == "fatima ben ali"

def test_remove_accents():
    assert normalize_name("Fatíma") == "fatima"


def test_remove_punctuation():
    assert normalize_name("Fatima-Ben Ali") == "fatima ben ali"