from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
import requests

from rag_service import ask_question
from functools import lru_cache
from threading import Lock
from time import perf_counter

# Store up to 128 previously generated answers
cached_ask = lru_cache(maxsize=128)(ask_question)

# Prevent simultaneous identical requests from
# generating the same answer multiple times
locks = [Lock() for _ in range(32)]


def get_answer(question: str):

    lock = locks[hash(question) % len(locks)]

    with lock:
        return cached_ask(question)

app = FastAPI(title="Employee Handbook Assistant")


class AskRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=1000)


class Source(BaseModel):
    file: str
    page: int
    score: float


class AskResponse(BaseModel):
    answer: str
    sources: list[Source]


@app.post("/ask", response_model=AskResponse)
def ask(body: AskRequest):
    # A synchronous endpoint suits the blocking requests and Chroma calls.
    try:
        start_time = perf_counter()

        result = get_answer(body.question)

        elapsed_time = perf_counter() - start_time

        print(f"Response time: {elapsed_time:.6f} seconds")
        print(f"Cache statistics: {cached_ask.cache_info()}")

        return result
    except requests.Timeout as exc:
        raise HTTPException(504, "Ollama timed out.") from exc
    except requests.ConnectionError as exc:
        raise HTTPException(503, "Cannot connect to Ollama.") from exc
    except requests.RequestException as exc:
        raise HTTPException(502, "Ollama request failed. Check the models.") from exc
