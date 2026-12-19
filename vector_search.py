import chromadb
import requests

client = chromadb.PersistentClient(path="chroma_db")

collection = client.get_collection(
    name="employee_handbook",
    embedding_function=None
)

question = input("Ask a question: ")

response = requests.post(
    "http://localhost:11434/api/embed",
    json={
        "model": "all-minilm",
        "input": question
    },
    timeout=60
)

response.raise_for_status()

embedding = response.json()["embeddings"][0]

results = collection.query(
    query_embeddings=[embedding],
    n_results=3
)

print("Stored chunks:", collection.count())

for document, metadata, distance in zip(
    results["documents"][0],
    results["metadatas"][0],
    results["distances"][0]
):
    print(f"\nSimilarity: {1 - distance:.4f}")
    print("Source:", metadata)
    print(document)