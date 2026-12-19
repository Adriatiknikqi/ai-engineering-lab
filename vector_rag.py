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


MIN_SIMILARITY = 0.30

relevant_chunks = []

for document, metadata, distance in zip(
    results["documents"][0],
    results["metadatas"][0],
    results["distances"][0]
):
    similarity = 1 - distance

    if similarity >= MIN_SIMILARITY:
        relevant_chunks.append({
            "text": document,
            "source": metadata["source"],
            "page": metadata["page"],
            "score": similarity
        })

if not relevant_chunks:
    print("Insufficient information.")
    raise SystemExit(0)

# Build context from retrieved chunks
context = "\n\n".join(
    f"[Source {i}]\n{chunk['text']}"
    for i, chunk in enumerate(relevant_chunks, start=1)
)

prompt = f"""
You are an employee handbook assistant.

Answer using only the provided context.
Do not invent information.
If the context is insufficient, say:
"Insufficient information."
Keep your answer concise.

Context:
{context}

Question:
{question}

Answer:
"""

# Generate the answer
response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "qwen2.5:1.5b",
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0
        }
    },
    timeout=120
)

response.raise_for_status()

print("\nAI Answer:")
print(response.json()["response"])

print("\nRetrieved sources:")

for chunk in relevant_chunks:
    print(
        f"{chunk['source']} | "
        f"Page {chunk['page']} | "
        f"Similarity: {chunk['score']:.4f}"
    )
