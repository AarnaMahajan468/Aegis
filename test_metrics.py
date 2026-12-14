from metrics import exact_match, normalized_match
from metrics import calculate_summary, category_summary


def test_exact_match_correct():
    assert exact_match("New Delhi", "New Delhi") is True


def test_exact_match_incorrect():
    assert exact_match("Mumbai", "New Delhi") is False


def test_exact_match_whitespace():
    assert exact_match("  New Delhi  ", "New Delhi") is True


def test_normalized_match_punctuation():
    assert normalized_match("New Delhi.", "New Delhi") is True


def test_normalized_match_case():
    assert normalized_match("NEW DELHI", "New Delhi") is True


def test_normalized_match_incorrect():
    assert normalized_match("Mumbai", "New Delhi") is False


def test_calculate_summary():

    results = [
        {"correct": True, "latency": 2.0},
        {"correct": False, "latency": 4.0},
        {"correct": True, "latency": 3.0}
    ]

    summary = calculate_summary(results)

    assert summary["total_questions"] == 3
    assert summary["correct_answers"] == 2
    assert summary["incorrect_answers"] == 1
    assert round(summary["accuracy"], 2) == 66.67
    assert summary["average_latency"] == 3.0


def test_category_summary():

    results = [
        {"category": "math", "correct": True, "latency": 2.0},
        {"category": "math", "correct": False, "latency": 4.0},
        {"category": "science", "correct": True, "latency": 3.0}
    ]

    summary = category_summary(results)

    assert summary["math"]["accuracy"] == 50.0
    assert summary["science"]["accuracy"] == 100.0

def test_invalid_verdict():

    results = [
        {"correct": True, "latency": 2.0},
        {"correct": None, "latency": 4.0}
    ]

    summary = calculate_summary(results)

    assert summary["invalid_verdicts"] == 1
    assert summary["incorrect_answers"] == 0
    assert summary["accuracy"] == 50.0