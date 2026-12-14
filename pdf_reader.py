
from pypdf import PdfReader

file_path = "documents/sample.pdf"

reader = PdfReader(file_path)

print("Total pages:", len(reader.pages))

for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""

    print(f"\n--- Page {index + 1} ---")
    print(text)
