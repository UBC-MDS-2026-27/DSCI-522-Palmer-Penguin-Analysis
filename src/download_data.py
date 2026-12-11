"""
Utility functions for downloading and saving raw CSV datasets.
"""

from pathlib import Path
import pandas as pd


def download_and_save_csv(
    url: str, write_to: str | Path, filename: str = "penguins.csv"
) -> Path:
    """Download a CSV file from a URL and save it locally.

    Parameters
    ----------
    url : str
        Source URL (or file path) pointing to a valid CSV dataset.
    write_to : str or pathlib.Path
        Directory where the downloaded CSV file will be saved. Created
        automatically (including parent directories) if it does not exist.
    filename : str, default="penguins.csv"
        Output CSV filename inside ``write_to``.

    Returns
    -------
    pathlib.Path
        Full path to the saved CSV file.

    Raises
    ------
    ValueError
        If ``url`` is empty/whitespace or if the downloaded CSV contains no rows.
    """
    if not isinstance(url, str) or not url.strip():
        raise ValueError("`url` must be a non-empty string.")

    if not filename or not filename.endswith(".csv"):
        raise ValueError("`filename` must be a non-empty string ending in '.csv'.")

    output_dir = Path(write_to)
    output_dir.mkdir(parents=True, exist_ok=True)

    raw_data = pd.read_csv(url)
    if raw_data.empty:
        raise ValueError(f"Downloaded dataset from '{url}' is empty.")

    output_path = output_dir / filename
    raw_data.to_csv(output_path, index=False)
    return output_path    