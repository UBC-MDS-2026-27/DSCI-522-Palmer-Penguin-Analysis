import os
import sys

import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.check_file_format import check_file_format

# ---- normal cases ----


def test_reads_normal_csv(tmp_path):
    """A plain comma-separated file comes back with the right shape."""
    f = tmp_path / "penguins.csv"
    f.write_text(
        "species,flipper_length_mm,body_mass_g\n"
        "Adelie,181,3750\n"
        "Gentoo,217,5200\n"
    )
    df = check_file_format(f)
    assert df.shape == (2, 3)
    assert list(df.columns) == ["species", "flipper_length_mm", "body_mass_g"]


def test_accepts_uppercase_extension_and_str_path(tmp_path):
    """.CSV in capitals and a str path both work."""
    f = tmp_path / "PENGUINS.CSV"
    f.write_text("species,body_mass_g\nAdelie,3750\n")
    df = check_file_format(str(f))
    assert df.shape == (1, 2)