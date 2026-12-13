
# AI Engineering Lab

A hands-on learning repository focused on AI engineering,
Large Language Models (LLMs), semantic search, and
Retrieval-Augmented Generation (RAG).

## Objectives

- Integrate local LLMs into software applications.
- Explore prompt engineering techniques.
- Generate and validate structured AI responses.
- Understand embeddings and vector similarity.
- Implement semantic search.
- Build and evaluate RAG applications.

## Technologies

- Python
- Ollama
- Qwen2.5 1.5B
- All-MiniLM
- Scikit-learn
- JSON Schema
- Requests

## Project Structure

| File | Description |
|---|---|
| main.py | Structured data extraction and validation |
| embeddings.py | Text-to-vector conversion |
| similarity.py | Cosine similarity calculation |
| semantic_search.py | Semantic product search |
| rag.py | RAG-based company knowledge assistant |

## Getting Started

### Prerequisites

- Python
- Ollama

### Install Dependencies

    pip install -r requirements.txt

### Download AI Models

    ollama pull qwen2.5:1.5b
    ollama pull all-minilm

### Run Examples

    python main.py
    python embeddings.py
    python similarity.py
    python semantic_search.py
    python rag.py

## Experiments and Findings

- Few-shot prompting improved extraction results in initial tests.
- JSON Schema helped enforce structured responses.
- Backend validation detected invalid quantities and prices.
- Semantic search identified relevant products without exact keyword matching.
- RAG provided contextual answers using a local knowledge base.
- Evaluation identified limitations in retrieval and answer generation.

## Current Limitations

- Small evaluation datasets.
- Local models may generate inaccurate information.
- Document embeddings are stored in memory.
- Similarity thresholds require further evaluation.
- The applications are educational prototypes.

## Roadmap

- [x] Local LLM integration
- [x] Prompt engineering
- [x] Structured outputs
- [x] Backend validation
- [x] Embeddings
- [x] Cosine similarity
- [x] Semantic search
- [x] Basic RAG implementation
- [ ] PDF processing
- [ ] Document chunking
- [ ] Persistent vector database
- [ ] Source citations
- [ ] Automated evaluation
- [ ] Tool calling
- [ ] AI agents

## Author

Adriatik Nikqi

Software Engineer | PHP | Laravel | .NET | AI Engineering
