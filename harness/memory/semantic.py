
import json
import math

from harness.config import Config
from harness.memory.repository import utc_now


def cosine_similarity(a, b):

    if len(a) != len(b):
        raise ValueError(
            "Embedding dimensions must match."
        )

    dot_product = sum(
        x * y for x, y in zip(a, b)
    )

    norm_a = math.sqrt(
        sum(x * x for x in a)
    )

    norm_b = math.sqrt(
        sum(x * x for x in b)
    )

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot_product / (norm_a * norm_b)


class SemanticMemory:

    def __init__(self, database, embeddings):

        self.database = database
        self.embeddings = embeddings

    def add(self, session_id, content):

        vector = None

        try:
            vector = self.embeddings.embed(
                "search_document: " + content
            )

        except Exception:
            # Retain episodic memory even when
            # the embedding service is unavailable.
            pass

        with self.database.connect() as connection:

            connection.execute("""
                INSERT INTO memories (
                    session_id,
                    content,
                    embedding,
                    embedding_model,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                session_id,
                content,
                json.dumps(vector)
                    if vector is not None
                    else None,
                self.embeddings.model,
                utc_now(),
            ))

    def search(self, query, limit=None):

        limit = limit or Config.MEMORY_TOP_K

        with self.database.connect() as connection:

            rows = connection.execute("""
                SELECT
                    memories.session_id,
                    memories.content,
                    memories.embedding,
                    sessions.status
                FROM memories
                JOIN sessions
                    ON memories.session_id = sessions.id
                WHERE memories.embedding IS NOT NULL
                  AND memories.embedding_model = ?
                  AND sessions.status = 'completed'
            """, (
                self.embeddings.model,
            )).fetchall()

        if not rows:
            return []

        query_vector = self.embeddings.embed(
            "search_query: " + query
        )

        results = []

        for row in rows:

            vector = json.loads(
                row["embedding"]
            )

            if len(vector) != len(query_vector):
                continue

            score = cosine_similarity(
                query_vector,
                vector,
            )

            if score >= Config.MEMORY_MIN_SIMILARITY:

                results.append({
                    "session_id": row["session_id"],
                    "content": row["content"],
                    "score": score,
                })

        results.sort(
            key=lambda item: item["score"],
            reverse=True,
        )

        return results[:limit]
