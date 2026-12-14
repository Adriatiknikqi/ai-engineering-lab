
from pathlib import Path
from pypdf import PdfReader


def chunk_text(text, chunk_size=100, overlap=20):
    if chunk_size <= 0 or not 0 <= overlap < chunk_size:
        raise ValueError("Invalid chunk size or overlap")

    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size

        chunk = " ".join(words[start:end])

        chunks.append(chunk)

        if end >= len(words):
            break

        start += chunk_size - overlap

    return chunks


def load_pdf_chunks(file_path, chunk_size=100, overlap=20):
    reader = PdfReader(file_path)

    all_chunks = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        page_chunks = chunk_text(
            text, chunk_size, overlap
        )

        for chunk_number, chunk in enumerate(page_chunks, start=1):
            all_chunks.append({
                "source": Path(file_path).name,
                "page": page_number,
                "chunk": chunk_number,
                "text": chunk
            })

    return all_chunks


if __name__ == "__main__":
    chunks = load_pdf_chunks("documents/sample.pdf")

    print("Total chunks:", len(chunks))

    for chunk in chunks:
        print(f"\n--- Page {chunk['page']} | Chunk {chunk['chunk']} ---")
        print("Words:", len(chunk["text"].split()))
        print(chunk["text"])
