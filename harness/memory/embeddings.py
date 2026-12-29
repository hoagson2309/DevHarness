
import json

from urllib.request import Request, urlopen

from harness.config import Config


class EmbeddingProvider:

    def __init__(self):

        self.model = Config.EMBEDDING_MODEL

        self.url = (
            Config.OLLAMA_URL.rstrip("/")
            + "/api/embed"
        )

    def embed_many(self, texts):

        if not texts:
            return []

        payload = json.dumps({
            "model": self.model,
            "input": texts,
            "truncate": False,
        }).encode("utf-8")

        request = Request(
            self.url,
            data=payload,
            headers={
                "Content-Type": "application/json"
            },
            method="POST",
        )

        with urlopen(
            request,
            timeout=60,
        ) as response:

            result = json.loads(
                response.read().decode("utf-8")
            )

        vectors = result["embeddings"]

        if len(vectors) != len(texts):
            raise ValueError(
                "Unexpected embedding count."
            )

        return vectors

    def embed(self, text):

        return self.embed_many([text])[0]
