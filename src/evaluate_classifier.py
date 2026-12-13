"""Reusable functions for evaluating classification predictions."""

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
)


def evaluate_classifier(
    y_true, y_pred, model_name
):
    """Calculate accuracy and macro-averaged classification metrics.

    Parameters
    ----------
    y_true : array-like
        True class labels.
    y_pred : array-like
        Predicted class labels, in the same order as ``y_true``.
    model_name : str
        Name to include with the resulting metrics.

    Returns
    -------
    dict[str, str | float]
        A row containing the model name, accuracy, macro precision,
        macro recall, and macro F1-score.

    Raises
    ------
    ValueError
        If ``y_true`` and ``y_pred`` do not contain the same number of
        samples.
    """
    return {
        "model": model_name,
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(
            y_true, y_pred, average="macro", zero_division=0
        ),
        "recall": recall_score(y_true, y_pred, average="macro", zero_division=0),
        "f1_score": f1_score(y_true, y_pred, average="macro", zero_division=0),
    }
