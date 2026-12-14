import json

from model_client import generate_response
from metrics import exact_match, normalized_match, semantic_similarity
from judge import judge_response

def load_dataset(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        dataset=json.load(file)
    return dataset



def evaluate_model(model, dataset):

    results = []

    for i, test in enumerate(dataset, start=1):


        print(f"Evaluating question {i}/{len(dataset)}")

        prompt = test["prompt"]
        expected = test["expected_answer"]

        answer, latency = generate_response(model, prompt)

        scores = {
            "exact_match": exact_match(answer, expected),
            "normalized_match": normalized_match(answer, expected),
            "semantic_similarity": semantic_similarity(answer, expected),
            "llm_judge": judge_response(prompt, expected, answer)
        }

        results.append({
            "id": test["id"],
            "category": test["category"],
            "prompt": prompt,
            "expected_answer": expected,
            "model_answer": answer,
            "latency": latency,
            "scores": scores,
            "correct": scores["llm_judge"]
        })

    return results