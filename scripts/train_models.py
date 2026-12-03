
"""
Train two logistic regression models using flipper length
and body mass separately, then save the fitted models.
"""

import click
import pandas as pd
import pickle
from pathlib import Path

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

@click.command()
@click.option(
    "--training-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the training dataset."
)
@click.option(
    "--model-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the trained models."
)
def main(training_data, model_to):
    output_dir = Path(model_to)
    output_dir.mkdir(parents=True, exist_ok=True)

    train_data = pd.read_csv(training_data)
    y_train = train_data["species"]

    # Train flipper length model
    flipper_model = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1000)
    )
    flipper_model.fit(
        train_data[["flipper_length_mm"]], y_train
    )

    # Train body mass model
    mass_model = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1000)
    )
    mass_model.fit(
        train_data[["body_mass_g"]], y_train
    )

    # Save models using pickle
    with open(output_dir / "flipper_model.pkl", "wb") as file:
        pickle.dump(flipper_model, file)

    with open(output_dir / "mass_model.pkl", "wb") as file:
        pickle.dump(mass_model, file)

    print("Both models trained and saved successfully.")


if __name__ == "__main__":
    main()
