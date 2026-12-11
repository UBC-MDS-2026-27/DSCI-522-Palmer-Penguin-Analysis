"""
Unit tests for src.download_data.download_and_save_csv.
"""

from pathlib import Path
import pandas as pd
import pytest

from src.download_data import download_and_save_csv


# --- Normal Cases ---

def test_download_and_save_csv_default_filename(tmp_path: Path) -> None:
    """Verify CSV data is saved to default 'penguins.csv'."""
    source_csv = tmp_path / "source.csv"
    expected_df = pd.DataFrame(
        {
            "species": ["Adelie", "Gentoo"],
            "flipper_length_mm": [181.0, 210.0],
            "body_mass_g": [3750.0, 5000.0],
        }
    )
    expected_df.to_csv(source_csv, index=False)

    out_dir = tmp_path / "raw"
    saved_path = download_and_save_csv(url=str(source_csv), write_to=out_dir)

    assert saved_path == out_dir / "penguins.csv"
    assert saved_path.exists()
    pd.testing.assert_frame_equal(pd.read_csv(saved_path), expected_df)


def test_download_and_save_csv_custom_filename(tmp_path: Path) -> None:
    """Verify custom filename and string output path work properly."""
    source_csv = tmp_path / "source.csv"
    expected_df = pd.DataFrame({"col_a": [1, 2], "col_b": ["x", "y"]})
    expected_df.to_csv(source_csv, index=False)

    out_dir = str(tmp_path / "custom_dir")
    saved_path = download_and_save_csv(
        url=str(source_csv), write_to=out_dir, filename="custom.csv"
    )

    assert saved_path == Path(out_dir) / "custom.csv"
    assert saved_path.exists()
    pd.testing.assert_frame_equal(pd.read_csv(saved_path), expected_df)


# --- Edge Cases ---


def test_download_and_save_csv_creates_nested_directories(tmp_path: Path) -> None:
    """Verify missing nested parent directories are created automatically."""
    source_csv = tmp_path / "source.csv"
    pd.DataFrame({"a": [1]}).to_csv(source_csv, index=False)

    nested_dir = tmp_path / "a" / "b" / "c"
    saved_path = download_and_save_csv(url=str(source_csv), write_to=nested_dir)

    assert nested_dir.is_dir()
    assert saved_path.exists()


def test_download_and_save_csv_overwrites_existing_file(tmp_path: Path) -> None:
    """Verify re-running overwrites an existing output CSV cleanly."""
    out_dir = tmp_path / "raw"
    out_dir.mkdir()
    pd.DataFrame({"old": [1]}).to_csv(out_dir / "penguins.csv", index=False)

    new_source = tmp_path / "new.csv"
    new_df = pd.DataFrame({"new": [42, 99]})
    new_df.to_csv(new_source, index=False)

    saved_path = download_and_save_csv(url=str(new_source), write_to=out_dir)
    pd.testing.assert_frame_equal(pd.read_csv(saved_path), new_df)


# --- Error Cases ---


@pytest.mark.parametrize("bad_url", ["", "   "])
def test_download_and_save_csv_empty_url_raises(tmp_path: Path, bad_url: str) -> None:
    """Verify empty or whitespace-only URLs raise ValueError."""
    with pytest.raises(ValueError, match="non-empty string"):
        download_and_save_csv(url=bad_url, write_to=tmp_path)


def test_download_and_save_csv_invalid_filename_raises(tmp_path: Path) -> None:
    """Verify non-CSV filenames raise ValueError."""
    source_csv = tmp_path / "source.csv"
    pd.DataFrame({"a": [1]}).to_csv(source_csv, index=False)

    with pytest.raises(ValueError, match=r"\.csv"):
        download_and_save_csv(
            url=str(source_csv), write_to=tmp_path, filename="output.txt"
        )


def test_download_and_save_csv_empty_dataset_raises(tmp_path: Path) -> None:
    """Verify a CSV with headers but zero rows raises ValueError."""
    empty_csv = tmp_path / "empty.csv"
    pd.DataFrame(columns=["species", "body_mass_g"]).to_csv(empty_csv, index=False)

    with pytest.raises(ValueError, match="empty"):
        download_and_save_csv(url=str(empty_csv), write_to=tmp_path)