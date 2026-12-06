"""
Download the original Palmer Penguins dataset
and save it as a CSV file.
"""

from pathlib import Path

import click
import pandas as pd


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
def main(url, write_to):
    # Create output directory if it doesn't exist
    output_dir = Path(write_to)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Download dataset
    raw_data = pd.read_csv(url)

    # Save raw dataset
    output_path = output_dir / "penguins.csv"
    raw_data.to_csv(output_path, index=False)

    print(f"Raw data saved to {output_path}")


if __name__ == "__main__":
    main()
