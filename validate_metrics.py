import json
from pathlib import Path


def load_annotated_results():
    results = []
    

    for file_path in Path("rescored_results").glob("*.json"):

        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        results.extend(data["results"])

    return results




def evaluate_metric(results, metric):
    correct = 0
    total = 0
    invalid = 0

    for result in results:

        human = result.get("human_verified")
        

        if human is None:
            continue

        prediction = result["scores"][metric]
        total += 1

        if prediction is None:
            invalid += 1
        elif prediction == human:
            correct += 1

    return {
        "accuracy": correct / total * 100 if total else None,
        "total": total,
        "correct": correct,
        "invalid": invalid
    }


if __name__ == "__main__":

    results = load_annotated_results()
    print("Responses loaded:", len(results))

    methods = [
        "exact_match",
        "normalized_match",
        "llm_judge"
    ]

    for method in methods:
        summary = evaluate_metric(results, method)
        print(method, summary)