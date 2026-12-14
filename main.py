from evaluator import load_dataset, evaluate_model
from metrics import calculate_summary
from storage import save_results
from metrics import category_summary

dataset = load_dataset("data/gsm8k_benchmark.json")

models = [
    "qwen2.5:0.5b",
    "qwen2.5:1.5b"
]

for model in models:
    print(f"\nEvaluating: {model}")

    results = evaluate_model(model, dataset)
    summary = calculate_summary(results)
    category_results = category_summary(results)

    for category, stats in category_results.items():
        print(f"\nCategory: {category}")
        print(f"Accuracy: {stats['accuracy']:.2f}%")
        print(f"Latency: {stats['average_latency']:.3f}s")

    for key, value in summary.items():
        print(f"{key}: {value}")

    print("-" * 40)
    file_path = save_results(model, results)
    print(f"Results saved to: {file_path}")