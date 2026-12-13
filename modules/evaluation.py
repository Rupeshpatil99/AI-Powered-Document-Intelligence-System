
import re
import json
from difflib import SequenceMatcher


def normalize(value):
    """Normalize values before comparison."""

    if value is None:
        return ""

    value = str(value).lower().strip()
    value = re.sub(r"\s+", " ", value)

    return value


def compare_field(actual, expected):
    """Compare one extracted field with its correct value."""

    actual_value = normalize(actual)
    expected_value = normalize(expected)

    if not expected_value:
        return None

    return actual_value == expected_value


def evaluate_extraction(predicted, expected):
    """
    Calculate field extraction accuracy.
    predicted = AI output
    expected = manually verified correct output
    """

    results = {}

    for field, expected_value in expected.items():

        actual_value = predicted.get(field)

        results[field] = {
            "expected": expected_value,
            "predicted": actual_value,
            "correct": compare_field(
                actual_value,
                expected_value
            )
        }

    evaluated = [
        item for item in results.values()
        if item["correct"] is not None
    ]

    total = len(evaluated)
    correct = sum(
        item["correct"] for item in evaluated
    )

    accuracy = (
        (correct / total) * 100
        if total else 0
    )

    return {
        "field_results": results,
        "total_fields": total,
        "correct_fields": correct,
        "accuracy": round(accuracy, 2)
    }


def evaluate_classification(predicted, expected):
    """Evaluate document type classification."""

    return normalize(predicted) == normalize(expected)


def evaluate_retrieval(retrieved_chunks, relevant_chunks):
    """
    Calculate Recall@K.
    Relevant chunks should be identified manually.
    """

    relevant = set(relevant_chunks)
    retrieved = set(retrieved_chunks)

    if not relevant:
        return 0

    matched = len(relevant.intersection(retrieved))

    return round(
        (matched / len(relevant)) * 100,
        2
    )


def evaluate_answer_similarity(predicted, expected):
    """
    Calculate text similarity.
    This is not a factual correctness score.
    """

    return round(
        SequenceMatcher(
            None,
            normalize(predicted),
            normalize(expected)
        ).ratio() * 100,
        2
    )
