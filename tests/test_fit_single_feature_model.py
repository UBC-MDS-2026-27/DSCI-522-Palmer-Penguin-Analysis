import pandas as pd
import pytest
from sklearn.pipeline import Pipeline

from src.fit_single_feature_model import fit_single_feature_model


@pytest.fixture
def penguins():
    return pd.DataFrame(
        {
            "species": ["Adelie"] * 4 + ["Chinstrap"] * 4 + ["Gentoo"] * 4,
            "flipper_length_mm": [
                181.0,
                186,
                190,
                193,
                195,
                197,
                199,
                201,
                210,
                215,
                220,
                225,
            ],
            "body_mass_g": [
                3500.0,
                3600,
                3700,
                3800,
                3650,
                3750,
                3850,
                3900,
                4800,
                5000,
                5200,
                5400,
            ],
            "island": ["Biscoe"] * 12,
        }
    )


# Normal case 1
def test_returns_fitted_pipeline_with_all_species(penguins):
    model = fit_single_feature_model(penguins, "flipper_length_mm")
    assert isinstance(model, Pipeline)
    assert list(model.classes_) == ["Adelie", "Chinstrap", "Gentoo"]


# Normal case 2
def test_uses_only_the_requested_feature(penguins):
    model = fit_single_feature_model(penguins, "body_mass_g")
    assert model.n_features_in_ == 1
    assert list(model.feature_names_in_) == ["body_mass_g"]
    assert len(model.predict(penguins[["body_mass_g"]])) == len(penguins)


# Edge case: only two species in the training data
def test_two_species_still_fits(penguins):
    two = penguins[penguins["species"] != "Chinstrap"]
    model = fit_single_feature_model(two, "flipper_length_mm")
    assert list(model.classes_) == ["Adelie", "Gentoo"]


# Error cases
def test_missing_feature_column_raises(penguins):
    with pytest.raises(ValueError, match="not found"):
        fit_single_feature_model(penguins, "bill_length_mm")


def test_non_numeric_feature_raises(penguins):
    with pytest.raises(TypeError, match="numeric"):
        fit_single_feature_model(penguins, "island")


def test_single_class_target_raises(penguins):
    one = penguins[penguins["species"] == "Adelie"]
    with pytest.raises(ValueError, match="two classes"):
        fit_single_feature_model(one, "flipper_length_mm")
