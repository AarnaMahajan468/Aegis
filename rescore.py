import json
from pathlib import Path

from metrics import exact_match, normalized_match, semantic_similarity
from judge import judge_response


def rescore_results(file_path):

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    for result in data["results"]:

        question = result["prompt"]
        expected = result["expected_answer"]
        answer = result["model_answer"]

        result["scores"] = {
            "exact_match": exact_match(answer, expected),
            "normalized_match": normalized_match(answer, expected),
            "semantic_similarity": semantic_similarity(answer, expected),
            "llm_judge": judge_response(question, expected, answer)
        }

    return data

def _rescored_path(original_path):
    filename = Path(original_path).stem
    return Path("rescored_results") / f"{filename}_rescored.json"


def save_rescored_results(data, original_path):
    file_path = _rescored_path(original_path)
    file_path.parent.mkdir(exist_ok=True)

    data["scoring_method"] = "multi_metric_v1"
    data["judge_model"] = "qwen2.5:1.5b"

    content = json.dumps(data, indent=4)
    with file_path.open("x", encoding="utf-8") as file:
        file.write(content)

    return file_path


if __name__ == "__main__":

    for file_path in Path("results").glob("*.json"):
        output_path = _rescored_path(file_path)
        if output_path.exists():
            print(f"Skipping existing output: {output_path}")
            continue

        print(f"Rescoring: {file_path.name}")

        data = rescore_results(file_path)

        try:
            saved_path = save_rescored_results(data, file_path)
        except FileExistsError:
            print(f"Skipping existing output: {output_path}")
            continue

        print(f"Saved to: {saved_path}")
