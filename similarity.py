
import requests
from sklearn.metrics.pairwise import cosine_similarity


def get_embedding(text):
    url = "http://localhost:11434/api/embed"

    payload = {
        "model": "all-minilm",
        "input": text
    }

    response = requests.post(url, json=payload, timeout=120)
    response.raise_for_status()

    return response.json()["embeddings"][0]


text_a = "A laptop suitable for software development."
text_b = "A portable computer for programmers."
text_c = "A football match between two teams."


# Generate embeddings
embedding_a = get_embedding(text_a)
embedding_b = get_embedding(text_b)
embedding_c = get_embedding(text_c)


# Calculate similarity
similarity_ab = cosine_similarity(
    [embedding_a], [embedding_b]
)[0][0]

similarity_ac = cosine_similarity(
    [embedding_a], [embedding_c]
)[0][0]


print("Similarity A and B:", similarity_ab)
print("Similarity A and C:", similarity_ac)
