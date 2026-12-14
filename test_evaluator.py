from evaluator import evaluate_model


def test_evaluate_model(monkeypatch):

    monkeypatch.setattr(
        "evaluator.generate_response",
        lambda model, prompt: ("391", 2.0)
    )

    monkeypatch.setattr(
        "evaluator.semantic_similarity",
        lambda response, expected: 1.0
    )

    monkeypatch.setattr(
        "evaluator.judge_response",
        lambda question, expected, response: True
    )

    dataset = [
        {
            "id": 1,
            "category": "mathematics",
            "prompt": "What is 17 multiplied by 23?",
            "expected_answer": "391"
        }
    ]

    results = evaluate_model("test-model", dataset)

    assert len(results) == 1
    assert results[0]["model_answer"] == "391"
    assert results[0]["latency"] == 2.0
    assert results[0]["correct"] is True
    assert results[0]["scores"]["exact_match"] is True