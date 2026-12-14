import re
import numpy as np
from embeddings import generate_embedding

def normalize_text(text):
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    text = " ".join(text.split())

    return text


def normalized_match(response, expected_answer):
    return normalize_text(response) == normalize_text(expected_answer)

def exact_match(response,expected_answer):
    response=response.strip().lower()
    expected_answer=expected_answer.strip().lower()
    return response==expected_answer

def calculate_summary(results):
    total = len(results)
 
    correct = sum(result["correct"] is True for result in results)
    invalid = sum(result["correct"] is None for result in results)

    accuracy = (correct / total) * 100

    average_latency = sum(
        result["latency"] for result in results
    ) / total

    return {
        "total_questions": total,
        "correct_answers": correct,
        "incorrect_answers": total - correct - invalid,
        "invalid_verdicts": invalid,
        "accuracy": accuracy,
        "average_latency": average_latency
    }


def semantic_similarity(response, expected_answer):

    A = np.array(generate_embedding(response))
    B = np.array(generate_embedding(expected_answer))

    similarity = np.dot(A, B) / (
        np.linalg.norm(A) * np.linalg.norm(B)
    )

    return float(similarity)


def category_summary(results):

    categories = {}

    for result in results:
        category = result["category"]

        if category not in categories:
            categories[category] = []

        categories[category].append(result)

    summary = {}

    for category, records in categories.items():
        summary[category] = calculate_summary(records)

    return summary
 

