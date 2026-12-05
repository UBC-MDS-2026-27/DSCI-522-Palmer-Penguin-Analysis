
"""Clean and validate the raw penguin data, and split it in two.

Clean the Palmer Penguins dataset and validate it, then split it into training and test sets

Validation checks (the script stops with an error if any check fails):
 1. Correct data file format: a .csv that parses into multiple columns.
 2. Correct column names: species, flipper_length_mm and body_mass_g exist.
 3. No empty observations: no row with all analysis columns missing.
 4. Missingness not beyond threshold: at most 5% missing per analysis column.
 5. Correct data types: species is text; flipper_length_mm and body_mass_g are numeric.
 6. No duplicate observations: no fully duplicated rows in the raw data.
 7. No outliers: flipper_length_mm within 170-235 mm, body_mass_g within 2500-6500 g.
 8. Correct category levels: species is only Adelie, Chinstrap or Gentoo, and has more than one level.
 9. Target distribution: each species makes up 10-60% of observations.
 10. Target-feature correlations (training data only): |r| < 0.95.
 11. Feature-feature correlations (training data only): |r| < 0.95.
"""

import click
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split

import pointblank as pb

TARGET = "species"
FEATURES = ["flipper_length_mm", "body_mass_g"]
ANALYSIS_COLS = [TARGET] + FEATURES

MAX_MISSING_FRAC = 0.05
SPECIES_LEVELS = ["Adelie", "Chinstrap", "Gentoo"]
MAX_ABS_CORR = 0.95

# any single failing row puts a step in the "error" state
STOP_ON_ANY_FAILURE = pb.Thresholds(error=1)

def stop_if_failed(validation, report_path):
    """Save the pointblank report, then stop the script if any step reached its error threshold."""
    report_path = Path(report_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(validation.get_tabular_report().as_raw_html())
    # pointblank only reports failures; this line makes it stop the script
    validation.assert_below_threshold(level="error")

# helper function for validation check 5
def column_types(d):
    """One-row table: 1 if a column has the expected type, else 0."""
    return pd.DataFrame([{
        "species_is_text": int(pd.api.types.is_string_dtype(d[TARGET])),
        "flipper_length_mm_is_numeric": int(pd.api.types.is_numeric_dtype(d["flipper_length_mm"])),
        "body_mass_g_is_numeric": int(pd.api.types.is_numeric_dtype(d["body_mass_g"])),
    }])

# validation check 2: correct column names: species, flipper_length_mm and body_mass_g exist
# validation check 3: no empty observations (no row with all analysis columns missing)
# validation check 4: missingness not beyond threshold: at most 5% missing per analysis column
# validation check 5: correct data types (species is text; flipper_length_mm and body_mass_g are numeric)
# validation check 6: no duplicate observations (no fully duplicated rows across all raw columns)
# validation check 7: no outliers (flipper_length_mm in 170-235 mm; body_mass_g in 2500-6500 g)
# validation check 8: correct category levels (species is only Adelie, Chinstrap or Gentoo, with more than one level)
# validation check 9: target follows expected distribution (each species makes up 10-60% of observations)
def validate_raw(df, report_path):
    """Checklist items 2-9 on the raw data (before cleaning and splitting)."""
    validation = (
        pb.Validate(data=df, tbl_name="penguins_raw", label="Raw penguin data checks", thresholds=STOP_ON_ANY_FAILURE)
        # 2. correct column names
        .col_exists(columns=ANALYSIS_COLS)
        # 3. no empty observations
        .col_vals_lt(
            columns="n_missing",
            value=len(ANALYSIS_COLS),
            pre=lambda d: d.assign(n_missing=d[ANALYSIS_COLS].isna().sum(axis=1)),
        )
        # 4. missingness not beyond threshold (at most 5% missing per column)
        .col_vals_le(
            columns=ANALYSIS_COLS,
            value=MAX_MISSING_FRAC,
            pre=lambda d: d[ANALYSIS_COLS].isna().mean().to_frame().T,
        )
        # 5. correct data types in each column
        .col_vals_eq(
            columns=["species_is_text", "flipper_length_mm_is_numeric", "body_mass_g_is_numeric"],
            value=1,
            pre=column_types,
        )
        # 6. no duplicate observations
        .rows_distinct()
        # 7. no outliers or anomalous values
        .col_vals_between(columns="flipper_length_mm", left=170, right=235, na_pass=True)
        .col_vals_between(columns="body_mass_g", left=2500, right=6500, na_pass=True)
        # 8. correct category levels (no string mismatches)
        .col_vals_in_set(columns=TARGET, set=SPECIES_LEVELS)
        # 8. and no single-value categories
        .col_vals_gt(
            columns=TARGET,
            value=1,
            pre=lambda d: d[[TARGET]].nunique().to_frame().T,
        )
        # 9. target follows expected distribution (each species is 10-60% of observations)
        .col_vals_between(
            columns=SPECIES_LEVELS,
            left=0.10,
            right=0.60,
            pre=lambda d: d[TARGET].value_counts(normalize=True).to_frame().T,
        )
        .interrogate()
    )
    stop_if_failed(validation, report_path)

# helper function for validation checks 10 and 11
def abs_corr_pairs(corr, rows, cols):
    """One-row table of |correlation| for each (row, col) pair, skipping self-pairs and repeats."""
    pairs = {}
    for r in rows:
        for c in cols:
            if r == c or f"{c}__{r}" in pairs:
                continue
            pairs[f"{r}__{c}"] = abs(corr.loc[r, c])
    return pd.DataFrame([pairs])


# validation check 10: no anomalous target-feature correlations (|r| < 0.95, training data only)
# validation check 11: no anomalous feature-feature correlations (|r| < 0.95, training data only)
def validate_train_correlations(train_df, report_path):
    """Checklist items 10-11 on the TRAINING data only (after the split), to avoid leaking test data."""
    # species is categorical, so one-hot encode it to correlate it with the features
    dummies = pd.get_dummies(train_df[TARGET], prefix=TARGET, dtype=float)
    combined = pd.concat([train_df[FEATURES], dummies], axis=1)
    corr = combined.corr()

    target_feature = abs_corr_pairs(corr, list(dummies.columns), FEATURES)
    feature_feature = abs_corr_pairs(corr, FEATURES, FEATURES)

    validation = (
        pb.Validate(data=train_df, tbl_name="penguins_train", label="Training data correlation checks", thresholds=STOP_ON_ANY_FAILURE)
        # 10. no anomalous target-feature correlations
        .col_vals_lt(
            columns=list(target_feature.columns),
            value=MAX_ABS_CORR,
            pre=lambda d: target_feature,
        )
        # 11. no anomalous feature-feature correlations
        .col_vals_lt(
            columns=list(feature_feature.columns),
            value=MAX_ABS_CORR,
            pre=lambda d: feature_feature,
        )
        .interrogate()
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
        raise ValueError(f"{path} parsed into a single column: wrong format or delimiter?")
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
    data = check_file_format(raw_data)
    validate_raw(data, "results/validation/raw_data_validation.html")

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

    # Correlation checks on training data only
    validate_train_correlations(train_data, "results/validation/train_correlation_validation.html")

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
