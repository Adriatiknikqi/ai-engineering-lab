
import requests
from sklearn.metrics.pairwise import cosine_similarity


def get_embedding(text):
    response = requests.post(
        "http://localhost:11434/api/embed",
        json={
            "model": "all-minilm",
            "input": text
        },
        timeout=120
    )

    response.raise_for_status()

    return response.json()["embeddings"][0]


# Company knowledge base
documents = [
    "Employees receive 25 days of annual leave.",
    "Employees work from 09:00 to 17:00.",
    "Employees can work remotely twice per week.",
    "The company provides laptops and monitors.",
    "Employees receive 500 euros annually for professional training."
]

# Generate document embeddings
document_embeddings = [
    get_embedding(document)
    for document in documents
]

# Receive employee question
question = input("Ask a question: ")

question_embedding = get_embedding(question)

# Semantic search
scores = cosine_similarity(
    [question_embedding],
    document_embeddings
)[0]

results = list(zip(documents, scores))

results.sort(key=lambda x: x[1], reverse=True)

# Retrieve relevant documents
threshold = 0.3

relevant_documents = [
    document
    for document, score in results[:3]
    if score >= threshold
]

if not relevant_documents:
    print("No relevant information found.")
    exit()

# Build context
context = "\n".join(relevant_documents)

print("\nRetrieved context:")
print(context)

# Build the LLM prompt
prompt = f"""
You are a helpful company knowledge assistant.

Rules:
1. Answer using only the provided context.
2. Understand the meaning of the question,
   even if it uses different words from the context.
3. Use simple logical deductions when supported
   by the context.
4. If the context partially answers the question,
   provide the available information and explain
   what is missing.
5. Never invent information.
6. If the context contains no relevant information,
   say "I do not have enough information."
7. Keep your answer short and direct.

Context:
{context}

Question:
{question}

Answer:
"""

# Generate the final answer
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
    timeout=180
)

response.raise_for_status()

print("\nAI Answer:")
print(response.json()["response"])
