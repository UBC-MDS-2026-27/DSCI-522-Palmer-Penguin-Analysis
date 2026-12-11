"""
Download the original Palmer Penguins dataset
and save it as a CSV file.
"""

import sys
from pathlib import Path

import click

# Ensure the project root is importable when running `python scripts/download_data.py`
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.download_data import download_and_save_csv


@click.command()
@click.option(
    "--url", type=str, required=True, help="URL of penguin csv file to download."
)
@click.option(
    "--write-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the raw data in (created if it doesn't exist).",
)
def main(url: str, write_to: str) -> None:
    output_path = download_and_save_csv(url=url, write_to=write_to)
    print(f"Raw data saved to {output_path}")


if __name__ == "__main__":
    main()