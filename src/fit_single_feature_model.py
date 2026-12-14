"""Fit a one-feature logistic regression classifier."""

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def fit_single_feature_model(train_df, feature, target="species", random_state=522):
    """Fit a standardized logistic regression model on one numeric feature.

    Parameters
    ----------
    train_df : pandas.DataFrame
        Training data containing `feature` and `target`.
    feature : str
        Name of the numeric predictor column.
    target : str, default "species"
        Name of the target column.
    random_state : int, default 522
        Seed passed to LogisticRegression.

    Returns
    -------
    sklearn.pipeline.Pipeline
        A fitted StandardScaler + LogisticRegression pipeline.

    Raises
    ------
    TypeError
        If `train_df` is not a DataFrame or `feature` is not numeric.
    ValueError
        If the data is empty, a column is missing, the feature has missing
        values, or the target has fewer than two classes.
    """
    if not isinstance(train_df, pd.DataFrame):
        raise TypeError("train_df must be a pandas DataFrame.")
    if train_df.empty:
        raise ValueError("train_df must not be empty.")
    missing = [col for col in (feature, target) if col not in train_df.columns]
    if missing:
        raise ValueError(f"Columns not found in train_df: {missing}")
    if not pd.api.types.is_numeric_dtype(train_df[feature]):
        raise TypeError(f"Feature '{feature}' must be numeric.")
    if train_df[feature].isna().any():
        raise ValueError(f"Feature '{feature}' contains missing values.")
    if train_df[target].nunique() < 2:
        raise ValueError("The target must contain at least two classes.")

    model = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1000, random_state=random_state),
    )
    model.fit(train_df[[feature]], train_df[target])
    return model
