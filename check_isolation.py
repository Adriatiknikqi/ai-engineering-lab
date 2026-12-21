"""Offline test. Run as a standalone process with python check_isolation.py."""
import os
import unittest
from unittest.mock import Mock, patch

import chromadb
from fastapi.testclient import TestClient


class IsolationTests(unittest.TestCase):
    def test_company_boundary(self):
        import api
        import security

        client = TestClient(api.app)
        collection = chromadb.EphemeralClient().create_collection(
            name="demo_isolation_test", embedding_function=None,
            configuration={"hnsw": {"space": "cosine"}},
        )
        collection.add(
            ids=["a", "b"],
            embeddings=[[1., 0.], [1., 0.]],
            documents=["A-only 25 days", "B-only 30 days"],
            metadatas=[{"company_id": "company_a", "source": "a.pdf", "page": 1},
                       {"company_id": "company_b", "source": "b.pdf", "page": 1}],
        )
        prompts = []

        def ollama(url, json, timeout):
            response = Mock()
            if url.endswith("/embed"):
                response.json.return_value = {"embeddings": [[1., 0.]]}
            else:
                prompts.append(json["prompt"])
                response.json.return_value = {"response": "demo"}
            return response

        def ask(key=None, **extra):
            return client.post("/ask", headers={"X-API-Key": key} if key else {},
                               json={"question": "Annual leave?", **extra})

        api.cached_ask.cache_clear()
        with patch.dict(security.KEYS, company_a="test-a", company_b="test-b"), \
             patch("rag_service.get_collection", return_value=collection), \
             patch("rag_service.requests.post", side_effect=ollama) as post:
            self.assertEqual(ask().status_code, 401)
            self.assertEqual(ask("bad").status_code, 401)
            self.assertEqual(ask("test-a", company_id="company_b").status_code, 422)
            post.assert_not_called()
            for tenant in "abba":
                response = ask("test-" + tenant)
                self.assertEqual(response.status_code, 200)
                self.assertEqual([s["file"] for s in response.json()["sources"]],
                                 [tenant + ".pdf"])
            self.assertEqual(len(prompts), 2)
            for i, expected in enumerate(["A-only", "B-only"]):
                self.assertIn(expected, prompts[i])
                self.assertNotIn(expected, prompts[1-i])
            info = api.cached_ask.cache_info()
            self.assertEqual((info.hits, info.misses), (2, 2))
            self.assertEqual(ask().status_code, 401)
            self.assertEqual(api.cached_ask.cache_info(), info)


if __name__ == "__main__":
    with patch.dict(os.environ, COMPANY_A_API_KEY="test-a", COMPANY_B_API_KEY="test-b"):
        unittest.main()
