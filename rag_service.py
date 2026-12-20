"""Shared retrieval and generation for the CLI and HTTP API."""
from functools import lru_cache
from pathlib import Path

import chromadb
import requests

DB_PATH = Path(__file__).resolve().parent / "chroma_db"
OLLAMA = "http://localhost:11434/api"
MIN_SIMILARITY = 0.30
FALLBACK = "Insufficient information."


@lru_cache(maxsize=1)
def get_collection():
    client = chromadb.PersistentClient(path=str(DB_PATH))
    return client.get_collection(name="employee_handbook", embedding_function=None)


def retrieve(question: str) -> list[dict]:
    response = requests.post(
        f"{OLLAMA}/embed",
        json={"model": "all-minilm", "input": question},
        timeout=60,
    )
    response.raise_for_status()
    embedding = response.json()["embeddings"][0]
    results = get_collection().query(query_embeddings=[embedding], n_results=3)

    chunks = []
    for text, metadata, distance in zip(
        results["documents"][0], results["metadatas"][0], results["distances"][0]
    ):
        # Assumes the collection was created with cosine distance.
        score = 1 - distance
        if score >= MIN_SIMILARITY:
            chunks.append({
                "text": text, "file": metadata["source"],
                "page": metadata["page"], "score": score,
            })
    return chunks


def ask_question(question: str) -> dict:
    chunks = retrieve(question)
    if not chunks:
        return {"answer": FALLBACK, "sources": []}

    context = "\n\n".join(
        f"[Source {i}]\n{chunk['text']}"
        for i, chunk in enumerate(chunks, start=1)
    )
    prompt = f"""You are an employee handbook assistant.
Answer using only the provided context. Do not invent information.
If the context is insufficient, say exactly "{FALLBACK}"
Keep your answer concise.

Context:
{context}

Question:
{question}

Answer:
"""
    response = requests.post(
        f"{OLLAMA}/generate",
        json={
            "model": "qwen2.5:1.5b", "prompt": prompt,
            "stream": False, "options": {"temperature": 0},
        },
        timeout=120,
    )
    response.raise_for_status()
    answer = response.json()["response"].strip() or FALLBACK
    # These are retrieved passages, not verified citations.
    sources = [
        {"file": c["file"], "page": c["page"], "score": round(c["score"], 4)}
        for c in chunks
    ]
    return {"answer": answer, "sources": sources}
