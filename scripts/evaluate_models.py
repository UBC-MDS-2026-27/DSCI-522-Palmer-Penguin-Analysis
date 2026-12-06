"""
Evaluate penguin classification models.

This script loads the trained models and test dataset, generates predictions,
calculates evaluation metrics, and saves the results.
"""

import click
import pandas as pd
import pickle
import altair as alt

from pathlib import Path
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)


def build_cm_df(y_true, y_pred, model_label, species_order):
    """Build a dataframe containing confusion matrix counts."""

    cm = confusion_matrix(
        y_true,
        y_pred,
        labels=species_order,
    )

    rows = []

    for i, actual in enumerate(species_order):
        for j, predicted in enumerate(species_order):
            rows.append(
                {
                    "Model": model_label,
                    "Actual Species": actual,
                    "Predicted Species": predicted,
                    "Count": int(cm[i, j]),
                }
            )

    return pd.DataFrame(rows)


@click.command()
@click.option(
    "--test-data",
    type=click.Path(exists=True),
    required=True,
    help="Path to the test dataset.",
)
@click.option(
    "--models-from",
    type=click.Path(exists=True, file_okay=False),
    required=True,
    help="Folder containing the trained pickle models.",
)
@click.option(
    "--figure-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the figure in (created if it doesn't exist).",
)
@click.option(
    "--table-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the table in (created if it doesn't exist).",
)
def main(test_data, models_from, figure_to, table_to):
    """Generate predictions and evaluate both penguin classification models."""

    figure_dir = Path(figure_to)
    figure_dir.mkdir(parents=True, exist_ok=True)

    table_dir = Path(table_to)
    table_dir.mkdir(parents=True, exist_ok=True)

    model_dir = Path(models_from)

    # Load test data
    test_data = pd.read_csv(test_data)
    y_test = test_data["species"]

    # Load trained models
    with open(model_dir / "flipper_model.pkl", "rb") as file:
        flipper_model = pickle.load(file)

    with open(model_dir / "mass_model.pkl", "rb") as file:
        mass_model = pickle.load(file)

    # Generate predictions
    y_pred_flipper = flipper_model.predict(test_data[["flipper_length_mm"]])
    y_pred_mass = mass_model.predict(test_data[["body_mass_g"]])

    predictions = pd.DataFrame(
        {
            "actual_species": y_test,
            "flipper_prediction": y_pred_flipper,
            "mass_prediction": y_pred_mass,
        }
    )

    # Save predictions
    predictions.to_csv(
        table_dir / "penguin_predictions.csv",
        index=False,
    )

    # Calculate evaluation metrics
    model_predictions = {
        "Flipper Length Model": y_pred_flipper,
        "Body Mass Model": y_pred_mass,
    }

    metrics = []

    for model_name, y_pred in model_predictions.items():
        metrics.append(
            {
                "model": model_name,
                "accuracy": accuracy_score(y_test, y_pred),
                "precision": precision_score(
                    y_test, y_pred, average="macro", zero_division=0
                ),
                "recall": recall_score(
                    y_test, y_pred, average="macro", zero_division=0
                ),
                "f1_score": f1_score(y_test, y_pred, average="macro", zero_division=0),
            }
        )

    comparison = pd.DataFrame(metrics)

    # Save model comparison
    comparison.to_csv(
        table_dir / "model_comparison.csv",
        index=False,
    )

    # Build combined confusion matrix data
    species_order = ["Adelie", "Chinstrap", "Gentoo"]

    cm_combined = pd.concat(
        [
            build_cm_df(y_test, y_pred_flipper, "Flipper Length Model", species_order),
            build_cm_df(y_test, y_pred_mass, "Body Mass Model", species_order),
        ],
        ignore_index=True,
    )

    # Create Altair confusion matrix chart
    base = alt.Chart(cm_combined).encode(
        x=alt.X(
            "Predicted Species:N",
            sort=species_order,
            title="Predicted Species",
        ),
        y=alt.Y(
            "Actual Species:N",
            sort=species_order,
            title="Actual Species",
        ),
    )

    heatmap = base.mark_rect().encode(
        color=alt.Color(
            "Count:Q",
            scale=alt.Scale(scheme="blues"),
            title="Penguin Count",
        )
    )

    text = base.mark_text(
        fontSize=13,
        fontWeight="bold",
    ).encode(
        text="Count:Q",
        color=alt.condition(
            alt.datum.Count > 15,
            alt.value("white"),
            alt.value("black"),
        ),
    )

    cm_chart = (
        (heatmap + text)
        .properties(
            width=220,
            height=220,
        )
        .facet(
            column=alt.Column(
                "Model:N",
                sort=[
                    "Flipper Length Model",
                    "Body Mass Model",
                ],
                title=None,
                header=alt.Header(
                    labelFontSize=13,
                    labelFontWeight="bold",
                ),
            )
        )
        .configure_axis(
            labelFontSize=11,
            titleFontSize=12,
        )
    )

    # Save confusion matrix as PNG
    cm_chart.save(figure_dir / "confusion_matrices.png")

    print("Testing and evaluation completed.")
    print("\nModel comparison:")
    print(comparison)


if __name__ == "__main__":
    main()
