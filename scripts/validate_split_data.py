
import click
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split

"""Clean and validate the raw penguin data, and split it in two.

Clean the Palmer Penguins dataset by selecting relevant columns,
removing missing values, and splitting it into training and test sets

TODO: Add description of the validation checks performed on the data.
"""

@click.command()
@click.option(
    "--raw-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the raw penguin data file (penguins.csv).",
)
@click.option(
    "--data-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the cleaned, training, and test data in "
    "(created if it doesn't exist).",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for the train/test split.",
)
def main(raw_data, data_to, seed):
    # Create output directory
    output_dir = Path(data_to)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Load raw data
    data = pd.read_csv(raw_data)

    # Select relevant columns and remove missing values
    data = data[
        ["species", "flipper_length_mm", "body_mass_g"]
    ].dropna()

    # Split into training and test sets
    train_data, test_data = train_test_split(
        data,
        test_size=0.25,
        random_state=seed,
        stratify=data["species"],
    )

    # Save processed datasets
    data.to_csv(output_dir / "penguins_cleaned.csv", index=False)
    train_data.to_csv(output_dir / "penguins_train.csv", index=False)
    test_data.to_csv(output_dir / "penguins_test.csv", index=False)

    print("Data cleaning and splitting completed.")
    print(f"Cleaned data: {len(data)} observations")
    print(f"Training data: {len(train_data)} observations")
    print(f"Test data: {len(test_data)} observations")


if __name__ == "__main__":
    main()
