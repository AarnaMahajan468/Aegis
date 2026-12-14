import requests
import time

URL = "http://localhost:11434/api/generate"


def generate_response(model, prompt):
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }

    start = time.perf_counter()

    response = requests.post(URL, json=payload, timeout=120)
    response.raise_for_status()

    end = time.perf_counter()

    result = response.json()

    latency = end - start

    return result["response"], latency