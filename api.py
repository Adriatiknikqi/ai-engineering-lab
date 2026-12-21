from functools import lru_cache
from threading import Lock
from time import perf_counter

from security import current_company
from fastapi import Depends
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
import requests

from rag_service import ask_question

app = FastAPI(title="Employee Handbook Assistant")


class AskRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    question: str = Field(min_length=1, max_length=1000)


class Source(BaseModel):
    file: str
    page: int
    score: float


class AskResponse(BaseModel):
    answer: str
    sources: list[Source]


cached_ask = lru_cache(maxsize=128)(ask_question)
locks = [Lock() for _ in range(32)]


@app.post("/ask", response_model=AskResponse)
def ask(body: AskRequest, company_id: str = Depends(current_company)):
    # A synchronous endpoint suits the blocking requests and Chroma calls.
    try:
        start = perf_counter()
        cache_key = (company_id, body.question)
        with locks[hash(cache_key) % len(locks)]:
            result = cached_ask(company_id, body.question)
        print(f"Response time: {perf_counter() - start:.6f} seconds")
        print("Cache statistics:", cached_ask.cache_info())
        return result
    except requests.Timeout as exc:
        raise HTTPException(504, "Ollama timed out.") from exc
    except requests.ConnectionError as exc:
        raise HTTPException(503, "Cannot connect to Ollama.") from exc
    except requests.RequestException as exc:
        raise HTTPException(502, "Ollama request failed. Check the models.") from exc
