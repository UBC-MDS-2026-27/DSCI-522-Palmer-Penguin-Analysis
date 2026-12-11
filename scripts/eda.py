"""
Generate descriptive statistics and exploratory
visualizations for the penguin training dataset.
"""

import os
import sys

import click
import pandas as pd
from pathlib import Path

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.create_boxplot import create_boxplot


@click.command()
@click.option(
    "--training-data",
    type=click.Path(exists=True),
    required=True,
    help="Path to the training data.",
)
@click.option(
    "--figure-to",
    type=click.Path(),
    required=True,
    help="Folder to save the figures in (created if it doesn't exist).",
)
@click.option(
    "--summary-stats-to",
    type=click.Path(),
    required=True,
    help="Folder to save the summary statistics in (created if it doesn't exist).",
)
def main(training_data, figure_to, summary_stats_to):
    figure_dir = Path(figure_to)
    summary_stats_dir = Path(summary_stats_to)
    figure_dir.mkdir(parents=True, exist_ok=True)
    summary_stats_dir.mkdir(parents=True, exist_ok=True)

    train_data = pd.read_csv(training_data)

    # Calculate descriptive statistics
    summary_stats = (
        train_data.groupby("species")
        .agg(
            Number_of_Penguins=("species", "size"),
            Mean_Flipper_Length=("flipper_length_mm", "mean"),
            SD_Flipper_Length=("flipper_length_mm", "std"),
            Mean_Body_Mass=("body_mass_g", "mean"),
            SD_Body_Mass=("body_mass_g", "std"),
        )
        .reset_index()
    )
    # Coefficients of variation (percent), calculated within each species.
    summary_stats["CV_Flipper_Length"] = (
        100 * summary_stats["SD_Flipper_Length"]
        / summary_stats["Mean_Flipper_Length"]
    )

    summary_stats["CV_Body_Mass"] = (
        100 * summary_stats["SD_Body_Mass"]
        / summary_stats["Mean_Body_Mass"]
    )

    summary_stats.to_csv(summary_stats_dir / "summary_stats.csv", index=False)

    # Flipper length boxplot
    flipper_chart = create_boxplot(
        train_data,
        "species:N",
        "flipper_length_mm:Q",
        "species:N",
        "Penguin Species",
        "Flipper Length (mm)",
        "Flipper Length by Penguin Species",
    )
    flipper_chart.save(figure_dir / "flipper_length_boxplot.png")

    # Body mass boxplot
    mass_chart = create_boxplot(
        train_data,
        "species:N",
        "body_mass_g:Q",
        "species:N",
        "Penguin Species",
        "Body Mass (g)",
        "Body Mass by Penguin Species",
    )

    mass_chart.save(figure_dir / "body_mass_boxplot.png")

    print("Exploratory analysis completed.")


if __name__ == "__main__":
    main()
