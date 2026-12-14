import pandas as pd
import pytest

from scripts.validate_split_data import species_shares_ok, validate_raw


def make_species(counts):
    """Build a valid penguin DataFrame with the given number of rows per species."""
    rows = []
    i = 0
    for species, n in counts.items():
        for _ in range(n):
            rows.append(
                {
                    "species": species,
                    "flipper_length_mm": 180.0 + i,
                    "body_mass_g": 3000.0 + 10 * i,
                }
            )
            i += 1
    return pd.DataFrame(rows)


def test_balanced_species_pass():
    df = make_species({"Adelie": 10, "Chinstrap": 10, "Gentoo": 10})
    assert species_shares_ok(df) == [True]


def test_missing_species_fails():
    # Without reindex() this passed: the two species left are 50% each
    df = make_species({"Adelie": 10, "Gentoo": 10})
    assert species_shares_ok(df) == [False]


def test_underrepresented_species_fails():
    df = make_species({"Adelie": 10, "Chinstrap": 1, "Gentoo": 10})
    assert species_shares_ok(df) == [False]


def test_validate_raw_passes_on_valid_data(tmp_path):
    df = make_species({"Adelie": 10, "Chinstrap": 10, "Gentoo": 10})
    validate_raw(df, tmp_path / "report.html")  # should not raise


def test_validate_raw_stops_when_species_missing(tmp_path):
    df = make_species({"Adelie": 10, "Gentoo": 10})
    with pytest.raises(AssertionError):
        validate_raw(df, tmp_path / "report.html")