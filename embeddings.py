import requests

URL = "http://localhost:11434/api/embed"


def generate_embedding(text):
    payload = {
        "model": "nomic-embed-text",
        "input": text
    }

    response = requests.post(URL, json=payload, timeout=120)
    response.raise_for_status()

    result = response.json()

    return result["embeddings"][0]

#temporary

if __name__ == "__main__":
    vector = generate_embedding("New Delhi")

    print(vector[:10])
    print("Dimensions:", len(vector))
    