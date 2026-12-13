
import requests

text = "A laptop suitable for software development."

url = "http://localhost:11434/api/embed"

payload = {
    "model": "all-minilm",
    "input": text
}

response = requests.post(url, json=payload, timeout=120)
response.raise_for_status()

embedding = response.json()["embeddings"][0]

print("Original text:", text)
print("Vector dimensions:", len(embedding))
print("First 10 values:", embedding[:10])
