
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


products = [
    "Lenovo ThinkPad for software engineers",
    "Nike football shoes",
    "Dell computer for professional programming",
    "Samsung washing machine",
    "Apple MacBook for developers",
    "Office chair with ergonomic support"
]

# Generate embeddings for all products
product_embeddings = [
    get_embedding(product) for product in products
]

# Customer search query
query = input("Search for a product: ")

query_embedding = get_embedding(query)

# Compare the query with every product
scores = cosine_similarity(
    [query_embedding], product_embeddings
)[0]

# Combine products with their similarity scores
results = list(zip(products, scores))

# Sort results from highest to lowest similarity
results.sort(key=lambda x: x[1], reverse=True)

print("\nSearch results:\n")


threshold = 0.3

for product, score in results:
    if score >= threshold:
        print(f"{score:.4f} - {product}")
