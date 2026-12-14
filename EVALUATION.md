# PDF RAG Evaluation

## Experiment 1 — Baseline

### Configuration

- Embedding model: All-MiniLM
- LLM: Qwen 2.5 (1.5B)
- Document: Fictional employee handbook (4 pages)
- Total chunks: 9
- Chunk size: 100 words
- Chunk overlap: 20 words
- Minimum cosine similarity: 0.30
- Top K: 3
- Temperature: 0

### Results

| Test | Result |
|---|---|
| Professional training budget | Passed |
| Carrying forward annual leave | Partially correct |
| Remote working days | Passed |
| Lost company laptop | Failed |
| Unknown CEO salary | Passed |

Fully correct answers: 3/5 (60%).

Citation compliance was evaluated separately.

## Experiment 2 — Extended Prompt

Added explicit instructions for preserving numerical limits, department names, source citations and policy conditions.

Two problematic questions were retested.

### Findings

- The annual leave answer still omitted the five-day limit.
- The model generated an incorrect source citation.
- The lost laptop answer still identified the wrong department.
- The model introduced additional unsupported instructions.
- No improvement was demonstrated on the two retested questions.

## Known Limitations

- Incomplete answers despite successful retrieval.
- Incorrect source attribution.
- Relevant chunks may rank below less applicable chunks.
- Unsupported information during answer generation.
- Repeated PDF headers and fixed-size chunk boundaries.
- Document embeddings are regenerated on every execution.
- The evaluation dataset is too small to establish production reliability.

## Future Improvements

- Persistent vector storage.
- Larger language model evaluation.
- Hybrid search.
- Document reranking.
- Improved chunking strategies.
- Automated answer and citation validation.
- Expanded evaluation dataset.