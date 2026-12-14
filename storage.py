import json
from pathlib import Path
from datetime import datetime


def save_results(model, results):
    folder = Path("results")
    folder.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f") #year month date, hour minute sec microsec
    model_name = model.replace(":", "_")

    file_path = folder / f"{model_name}_{timestamp}.json"

    data = {
        "model": model,
        "timestamp": timestamp,
        "scoring_method": "multi_metric_v2",
        "judge_model": "qwen2.5:1.5b",
        "results": results
    }

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    return file_path