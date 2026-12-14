from validate_metrics import load_annotated_results

results = load_annotated_results()

for result in results:

    human = result.get("human_verified")
    judge = result["scores"]["llm_judge"]

    if human is None:
        continue

    if human != judge:
        print("Question:", result["prompt"])
        print("Expected:", result["expected_answer"])
        print("Model answer:", result["model_answer"])
        print("Human verdict:", human)
        print("Judge verdict:", judge)