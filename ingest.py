
import chromadb
import requests

from chunking import load_pdf_chunks


def get_embedding(text):
    response = requests.post(
        "http://localhost:11434/api/embed",
        json={
            "model": "all-minilm",
            "input": text
        },
        timeout=60
    )

    response.raise_for_status()

    return response.json()["embeddings"][0]


# Connect to a persistent vector database
client = chromadb.PersistentClient(
    path="chroma_db"
)

# Create a collection using cosine distance
collection = client.get_or_create_collection(
    name="employee_handbook",
    embedding_function=None,
    configuration={
        "hnsw": {
            "space": "cosine"
        }
    }
)

# Load and split our PDF
chunks = load_pdf_chunks("documents/sample.pdf")

# Store each chunk and its embedding
for chunk in chunks:
    embedding = get_embedding(chunk["text"])

    chunk_id = (
        f"{chunk['source']}-"
        f"{chunk['page']}-"
        f"{chunk['chunk']}"
    )

    collection.upsert(
        ids=[chunk_id],
        embeddings=[embedding],
        documents=[chunk["text"]],
        metadatas=[{
            "source": chunk["source"],
            "page": chunk["page"],
            "chunk": chunk["chunk"]
        }]
    )

    print(f"Stored: {chunk_id}")

print("\nTotal stored chunks:", collection.count())
