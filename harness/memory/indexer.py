
import hashlib
import json

from harness.config import Config
from harness.tools import filesystem
from harness.memory.semantic import cosine_similarity


class WorkspaceIndexer:

    EXTENSIONS = {
        ".py",
        ".c",
        ".cpp",
        ".h",
        ".hpp",
        ".js",
        ".ts",
        ".tsx",
        ".java",
        ".rs",
        ".go",
        ".md",
        ".cmake",
    }

    def __init__(self, database, embeddings):

        self.database = database
        self.embeddings = embeddings

    @staticmethod
    def chunk_text(text):

        size = Config.CODE_CHUNK_SIZE
        overlap = Config.CODE_CHUNK_OVERLAP

        if not 0 <= overlap < size:
            raise ValueError("Invalid chunk settings.")

        chunks = []

        step = size - overlap

        for start in range(0, len(text), step):

            chunks.append(
                text[start:start + size]
            )

            if start + size >= len(text):
                break

        return chunks

    def index(self):

        indexed = 0
        skipped = 0
        processed = 0

        root = filesystem.WORKSPACE

        seen_paths = set()

        for file in sorted(root.rglob("*")):

            if (
                not file.is_file()
                or file.is_symlink()
                or file.suffix.lower()
                    not in self.EXTENSIONS
            ):
                continue

            relative = file.relative_to(
                root
            ).as_posix()

            try:
                content = filesystem.read_file(
                    relative
                )

            except (OSError, ValueError):
                continue

            seen_paths.add(relative)

            if processed >= Config.MAX_INDEX_FILES:
                continue

            processed += 1

            digest = hashlib.sha256(
                content.encode("utf-8")
            ).hexdigest()

            with self.database.connect() as connection:

                existing = connection.execute("""
                    SELECT content_hash,
                           embedding_model
                    FROM code_chunks
                    WHERE path = ?
                    LIMIT 1
                """, (relative,)).fetchone()

            if (
                existing
                and existing["content_hash"] == digest
                and existing["embedding_model"]
                    == self.embeddings.model
            ):
                skipped += 1
                continue

            chunks = self.chunk_text(content)

            vectors = []

            # Process embeddings in small batches.
            for start in range(0, len(chunks), 16):

                batch = chunks[start:start + 16]

                vectors.extend(
                    self.embeddings.embed_many([
                        "search_document: "
                        + relative
                        + "\n"
                        + chunk
                        for chunk in batch
                    ])
                )

            with self.database.connect() as connection:

                connection.execute("""
                    DELETE FROM code_chunks
                    WHERE path = ?
                """, (relative,))

                connection.executemany("""
                    INSERT INTO code_chunks (
                        path,
                        chunk_index,
                        content,
                        content_hash,
                        embedding,
                        embedding_model
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                """, [
                    (
                        relative,
                        index,
                        chunk,
                        digest,
                        json.dumps(vector),
                        self.embeddings.model,
                    )
                    for index, (chunk, vector)
                    in enumerate(zip(chunks, vectors))
                ])

            indexed += 1

        # Remove deleted or inaccessible files.
        with self.database.connect() as connection:

            rows = connection.execute("""
                SELECT DISTINCT path
                FROM code_chunks
            """).fetchall()

            for row in rows:

                if row["path"] not in seen_paths:

                    connection.execute("""
                        DELETE FROM code_chunks
                        WHERE path = ?
                    """, (row["path"],))

        return {
            "indexed": indexed,
            "unchanged": skipped,
        }

    def search(self, query, limit=3):

        query_vector = self.embeddings.embed(
            "search_query: " + query
        )

        with self.database.connect() as connection:

            rows = connection.execute("""
                SELECT
                    path,
                    chunk_index,
                    content,
                    content_hash,
                    embedding
                FROM code_chunks
                WHERE embedding_model = ?
            """, (
                self.embeddings.model,
            )).fetchall()

        results = []
        file_hashes = {}

        for row in rows:

            path = row["path"]

            # Do not retrieve stale source code.
            if path not in file_hashes:

                try:
                    current = filesystem.read_file(path)

                    file_hashes[path] = hashlib.sha256(
                        current.encode("utf-8")
                    ).hexdigest()

                except (OSError, ValueError):
                    file_hashes[path] = None

            if (
                file_hashes[path]
                != row["content_hash"]
            ):
                continue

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
                    "path": path,
                    "chunk_index": row["chunk_index"],
                    "content": row["content"],
                    "score": score,
                })

        results.sort(
            key=lambda item: item["score"],
            reverse=True,
        )

        return results[:limit]
