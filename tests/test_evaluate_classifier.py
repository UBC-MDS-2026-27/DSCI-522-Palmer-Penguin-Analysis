import pytest

from src.evaluate_classifier import evaluate_classifier


PERFECT_TEST_DATA = {
    "y_true": ["Adelie", "Chinstrap", "Gentoo"],
    "y_pred": ["Adelie", "Chinstrap", "Gentoo"],
    "model_name": "Flipper Length Model",
}
PERFECT_EXPECTED = {
    "model": "Flipper Length Model",
    "accuracy": 1.0,
    "precision": 1.0,
    "recall": 1.0,
    "f1_score": 1.0,
}

PARTIAL_TEST_DATA = {
    "y_true": ["Adelie", "Adelie", "Chinstrap", "Chinstrap"],
    "y_pred": ["Adelie", "Chinstrap", "Chinstrap", "Chinstrap"],
    "model_name": "Flipper Length Model",
}
PARTIAL_EXPECTED = {
    "accuracy": 0.75,
    "precision": 5 / 6,
    "recall": 0.75,
    "f1_score": 11 / 15,
}

UNPREDICTED_CLASS_TEST_DATA = {
    "y_true": ["Adelie", "Chinstrap"],
    "y_pred": ["Adelie", "Adelie"],
    "model_name": "Body Mass Model",
}
UNPREDICTED_CLASS_EXPECTED = {
    "accuracy": 0.5,
    "precision": 0.25,
    "recall": 0.5,
    "f1_score": 1 / 3,
}

MISMATCHED_TEST_DATA = {
    "y_true": ["Adelie", "Chinstrap"],
    "y_pred": ["Adelie"],
    "model_name": "Body Mass Model",
}


def test_evaluate_classifier_perfect_predictions():
    """Perfect predictions produce a metric row with all scores equal to one."""
    result = evaluate_classifier(**PERFECT_TEST_DATA)

    assert result == PERFECT_EXPECTED


def test_evaluate_classifier_partial_predictions():
    """A partly correct classifier returns the expected macro-averaged scores."""
    result = evaluate_classifier(**PARTIAL_TEST_DATA)

    assert {
        metric: result[metric] for metric in PARTIAL_EXPECTED
    } == pytest.approx(PARTIAL_EXPECTED)


def test_evaluate_classifier_handles_unpredicted_class():
    """A class with no predicted samples receives zero precision and F1."""
    result = evaluate_classifier(**UNPREDICTED_CLASS_TEST_DATA)

    assert {
        metric: result[metric] for metric in UNPREDICTED_CLASS_EXPECTED
    } == pytest.approx(UNPREDICTED_CLASS_EXPECTED)


def test_evaluate_classifier_rejects_different_sample_counts():
    """Metric calculation rejects actual and predicted labels of different lengths."""
    with pytest.raises(ValueError, match="inconsistent numbers of samples"):
        evaluate_classifier(**MISMATCHED_TEST_DATA)
