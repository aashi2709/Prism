import requests


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen3:8b"


def generate_answer(prompt: str) -> str:
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False,
        },
        timeout=300,
    )

    response.raise_for_status()

    data = response.json()
    return data["response"]


if __name__ == "__main__":
    answer = generate_answer(
        "Explain the quadratic formula to a Class 10 student in simple language."
    )
    print(answer)
