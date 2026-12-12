import os
import sys

import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.check_file_format import check_file_format

# test data
# valid data
VALID_CSV = (
    "species,flipper_length_mm,body_mass_g\n"
    "Adelie,181,3750\n"
    "Gentoo,217,5200\n"
)
TWO_COL_CSV = "species,body_mass_g\nAdelie,3750\n"

# edge data
HEADER_ONLY_CSV = "species,body_mass_g\n"

# error data
SEMICOLON_CSV = "species;body_mass_g\nAdelie;3750\n"

# valid cases
def test_reads_normal_csv(tmp_path):
    """A plain comma-separated file comes back with the right shape and columns."""
    f = tmp_path / "penguins.csv"
    f.write_text(VALID_CSV)
    df = check_file_format(f)
    assert df.shape == (2, 3)
    assert list(df.columns) == ["species", "flipper_length_mm", "body_mass_g"]


def test_accepts_uppercase_extension_and_str_path(tmp_path):
    """.CSV in capitals and a str path (not a Path) both work."""
    f = tmp_path / "PENGUINS.CSV"
    f.write_text(TWO_COL_CSV)
    df = check_file_format(str(f))
    assert df.shape == (1, 2)
    assert df.loc[0, "species"] == "Adelie"

# edge case
def test_header_only_csv_returns_empty_dataframe(tmp_path):
    """A file with column names but no rows is still a valid CSV: 0 rows, 2 columns."""
    f = tmp_path / "empty_rows.csv"
    f.write_text(HEADER_ONLY_CSV)
    df = check_file_format(f)
    assert df.shape == (0, 2)
    assert list(df.columns) == ["species", "body_mass_g"]

# error cases
def test_wrong_extension_raises(tmp_path):
    """A file that doesn't end in .csv is rejected, even if its contents are fine."""
    f = tmp_path / "penguins.txt"
    f.write_text(TWO_COL_CSV)
    with pytest.raises(ValueError, match="Expected a .csv file"):
        check_file_format(f)


def test_wrong_delimiter_raises(tmp_path):
    """A semicolon-separated file reads as one column and is rejected."""
    f = tmp_path / "penguins.csv"
    f.write_text(SEMICOLON_CSV)
    with pytest.raises(ValueError, match="single column"):
        check_file_format(f)