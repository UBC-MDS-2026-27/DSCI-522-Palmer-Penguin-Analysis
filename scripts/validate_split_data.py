"""Clean and validate the raw penguin data, and split it in two.

Clean the Palmer Penguins dataset and validate it, then split it into training and test sets

Validation checks (the script stops with an error if any check fails):
 1. Correct data file format: a .csv that parses into multiple columns.
 2. Correct column names: species, flipper_length_mm and body_mass_g exist.
 3. No empty observations: no row with all analysis columns missing.
 4. Missingness not beyond threshold: no missing values in species; under 5% missing per feature column.
 5. Correct data types: species is text; flipper_length_mm and body_mass_g are numeric.
 6. No duplicate observations: no fully duplicated rows in the raw data.
 7. No outliers: flipper_length_mm within 170-235 mm, body_mass_g within 2500-6500 g.
 8. Correct category levels: species is only Adelie, Chinstrap or Gentoo, and has more than one level.
 9. Target distribution: all three species are present and each makes up at least 10% of observations.
 10. Target-feature correlations (training data only): |r| < 0.95.
 11. Feature-feature correlations (training data only): |r| < 0.95.
"""

import click
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split

import pointblank as pb
import numpy as np

TARGET = "species"
FEATURES = ["flipper_length_mm", "body_mass_g"]
ANALYSIS_COLS = [TARGET] + FEATURES

MAX_MISSING_FRAC = 0.05
SPECIES_LEVELS = ["Adelie", "Chinstrap", "Gentoo"]
MIN_CLASS_SHARE = 0.10
MAX_ABS_CORR = 0.95

# any single failing row puts a step in the "error" state
STOP_ON_ANY_FAILURE = pb.Thresholds(error=1)

# pandas 3 stores text columns as "str"; older versions use "object"
TEXT_DTYPE = "str" if int(pd.__version__.split(".")[0]) >= 3 else "object"


def stop_if_failed(validation, report_path):
    """Save the pointblank report, then stop the script if any step reached its error threshold."""
    report_path = Path(report_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(validation.get_tabular_report().as_raw_html())
    # pointblank only reports failures; this line makes it stop the script
    validation.assert_below_threshold(level="error")

def species_shares_ok(d):
    """Check 9: every expected species makes up at least MIN_CLASS_SHARE of rows.
    reindex() adds any species missing from the data with a share of 0,
    so a species that was removed entirely also fails the check.
    """
    shares = (
        d[TARGET]
        .value_counts(normalize=True)
        .reindex(SPECIES_LEVELS, fill_value=0)
    )
    return [bool((shares >= MIN_CLASS_SHARE).all())]

# validation check 2: correct column names: species, flipper_length_mm and body_mass_g exist
# validation check 3: no empty observations (no row with all analysis columns missing)
# validation check 4: missingness not beyond threshold (no missing species; error once 5% or more of a feature column is missing)
# validation check 5: correct data types (species is text; flipper_length_mm and body_mass_g are float64)
# validation check 6: no duplicate observations (no fully duplicated rows across all raw columns)
# validation check 7: no outliers (flipper_length_mm in 170-235 mm; body_mass_g in 2500-6500 g)
# validation check 8: correct category levels (species is only Adelie, Chinstrap or Gentoo, with more than one level)
# validation check 9: target follows expected distribution (each species makes up at least 10% of observations)
def validate_raw(df, report_path):
    """Checklist items 2-9 on the raw data (before cleaning and splitting)."""
    schema = pb.Schema(
        columns=[
            (TARGET, TEXT_DTYPE),
            ("flipper_length_mm", "float64"),
            ("body_mass_g", "float64"),
        ]
    )
    validation = (
        pb.Validate(
            data=df,
            tbl_name="penguins_raw",
            label="Raw penguin data checks",
            thresholds=STOP_ON_ANY_FAILURE,
        )
        # 2. correct column names
        .col_exists(columns=ANALYSIS_COLS)
        # 3. no empty observations (rows_complete() would be too strict, so a custom check)
        .specially(
            expr=lambda d: [bool(not d[ANALYSIS_COLS].isna().all(axis=1).any())],
            brief="No row has all analysis columns missing",
        )
        # 4. missingness not beyond threshold (no missing species; error once 5% of a feature column is missing)
        .col_vals_not_null(columns=TARGET)
        .col_vals_not_null(
            columns=FEATURES,
            thresholds=pb.Thresholds(error=MAX_MISSING_FRAC),
        )
        # 5. correct data types in each column
        .col_schema_match(schema=schema, complete=False, in_order=False)
        # 6. no duplicate observations
        .rows_distinct()
        # 7. no outliers or anomalous values
        .col_vals_between(
            columns="flipper_length_mm", left=170, right=235, na_pass=True
        )
        .col_vals_between(columns="body_mass_g", left=2500, right=6500, na_pass=True)
        # 8. correct category levels (no string mismatches)
        .col_vals_in_set(columns=TARGET, set=SPECIES_LEVELS)
        # 8. and no single-value categories
        .specially(
            expr=lambda d: [bool(d[TARGET].nunique() > 1)],
            brief="species has more than one level",
        )
        # 9. target follows expected distribution: every expected species is present
        #    and makes up at least 10% of observations
        .specially(
            expr=species_shares_ok,
            brief="All three species present, each at least 10 percent of observations",
        )
        .interrogate()
    )
    stop_if_failed(validation, report_path)


# validation check 10: no anomalous target-feature correlations (|r| < 0.95, training data only)
# validation check 11: no anomalous feature-feature correlations (|r| < 0.95, training data only)
def validate_train_correlations(train_df, report_path):
    """Checklist items 10-11 on the TRAINING data only (after the split), to avoid leaking test data."""

    def max_target_feature_corr(d):
        # .corr() fails on text, so turn species into one 0/1 column per species first
        is_species = pd.get_dummies(d[TARGET], dtype=int)
        return max(
            d[FEATURES].corrwith(is_species[s]).abs().max() for s in is_species.columns
        )

    def max_feature_feature_corr(d):
        corr = d[FEATURES].corr().abs()
        off_diagonal = corr.where(
            ~np.eye(len(corr), dtype=bool)
        )  # ignore each feature with itself
        return off_diagonal.max().max()

    validation = (
        pb.Validate(
            data=train_df,
            tbl_name="penguins_train",
            label="Training data correlation checks",
            thresholds=STOP_ON_ANY_FAILURE,
        )
        # 10. no anomalous target-feature correlations
        .specially(
            expr=lambda d: [bool(max_target_feature_corr(d) < MAX_ABS_CORR)],
            brief="All target-feature |r| < 0.95",
        )
        # 11. no anomalous feature-feature correlations
        .specially(
            expr=lambda d: [bool(max_feature_feature_corr(d) < MAX_ABS_CORR)],
            brief="All feature-feature |r| < 0.95",
        ).interrogate()
    )
    stop_if_failed(validation, report_path)


# validation check 1: correct data file format
def check_file_format(path):
    """Checklist 1: correct data file format. Must pass before pointblank can read the data"""
    if Path(path).suffix.lower() != ".csv":
        raise ValueError(f"Expected a .csv file, got: {path}")
    try:
        df = pd.read_csv(path)
    except Exception as e:
        raise ValueError(f"Could not read {path} as a CSV: {e}")
    if df.shape[1] < 2:
        raise ValueError(
            f"{path} parsed into a single column: wrong format or delimiter?"
        )
    return df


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
    "--validation-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the data validation reports in "
    "(created if it doesn't exist).",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for the train/test split.",
)
def main(raw_data, data_to, validation_to, seed):
    # Create output directory
    output_dir = Path(data_to)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Load raw data
    data = check_file_format(raw_data)
    validate_raw(data, Path(validation_to) / "raw_data_validation.html")

    # Select relevant columns and remove missing values
    data = data[["species", "flipper_length_mm", "body_mass_g"]].dropna()

    # Split into training and test sets
    train_data, test_data = train_test_split(
        data,
        test_size=0.25,
        random_state=seed,
        stratify=data["species"],
    )

    # Correlation checks on training data only
    validate_train_correlations(
        train_data, Path(validation_to) / "train_correlation_validation.html"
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
