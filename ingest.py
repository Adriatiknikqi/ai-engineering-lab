"""Run from the project root. Only use fictional handbooks in this demo."""
from pathlib import Path

import chromadb
import requests

from chunking import load_pdf_chunks

ROOT = Path(__file__).resolve().parent
COLLECTION_NAME = "employee_handbook_v2"
# This trusted local configuration assigns ownership, never a request field.
HANDBOOKS = {
    "company_a": "documents/sample.pdf",
    "company_b": "documents/company_b.pdf",
}


def get_embedding(text):
    response = requests.post(
        "http://localhost:11434/api/embed",
        json={"model": "all-minilm", "input": text},
        timeout=60,
    )
    response.raise_for_status()
    return response.json()["embeddings"][0]


def prepare(company_id, path):
    records = {}
    for chunk in load_pdf_chunks(str(path)):
        page, number = int(chunk["page"]), int(chunk["chunk"])
        chunk_id = f"{company_id}:{path.name}:{page}:{number}"
        if chunk_id in records:
            raise ValueError(f"Duplicate chunk: {chunk_id}")
        text = chunk["text"]
        metadata = {
            "company_id": company_id,
            "source": path.name,
            "page": page,
            "chunk": number,
        }
        records[chunk_id] = (text, metadata, get_embedding(text))
    if not records:
        raise ValueError(f"No chunks extracted from {path.name}")
    return records


def store(collection, company_id, records):
    # Each company has exactly one handbook in this exercise.
    scope = {"company_id": company_id}
    old = set(collection.get(where=scope, include=[])["ids"])
    collection.upsert(
        ids=list(records),
        documents=[row[0] for row in records.values()],
        metadatas=[row[1] for row in records.values()],
        embeddings=[row[2] for row in records.values()],
    )
    # Remove obsolete chunks only inside this company's demo data.
    stale = old.difference(records)
    if stale:
        collection.delete(ids=sorted(stale), where=scope)
    saved = collection.get(where=scope, include=["metadatas"])
    if set(saved["ids"]) != set(records):
        raise RuntimeError(f"Unexpected IDs for {company_id}")
    for key, meta in zip(saved["ids"], saved["metadatas"]):
        if meta != records[key][1]:
            raise RuntimeError(f"Metadata mismatch for {key}")
    print(f"{company_id}: {len(records)} chunks verified")


def main():
    # Finish extraction and embedding before writing either handbook.
    prepared = {company: prepare(company, ROOT / filename)
                for company, filename in HANDBOOKS.items()}
    client = chromadb.PersistentClient(path=str(ROOT / "chroma_db"))
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=None,
        configuration={"hnsw": {"space": "cosine"}},
    )
    for company, records in prepared.items():
        store(collection, company, records)
    total = collection.count()
    if total != sum(map(len, prepared.values())):
        raise RuntimeError("Unexpected extra records in the demo collection")
    print(f"{COLLECTION_NAME}: {total} total chunks")


if __name__ == "__main__":
    main()
