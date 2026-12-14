import json
from datasets import load_dataset

dataset = load_dataset(
    "openai/gsm8k",
    "main",
    split="test"
)

sample = dataset.shuffle(seed=42).select(range(20))

benchmark = []

for i, item in enumerate(sample, start=1):

    answer = item["answer"].split("####")[-1].strip()

    benchmark.append({
        "id": i,
        "category": "mathematics",
        "prompt": item["question"] + "\nReturn only the final numerical answer.",
        "expected_answer": answer
    })

with open("data/gsm8k_benchmark.json", "w", encoding="utf-8") as file:
    json.dump(benchmark, file, indent=4)

print("Questions saved:", len(benchmark))