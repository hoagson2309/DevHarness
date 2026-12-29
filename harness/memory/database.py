
import sqlite3

from pathlib import Path
from contextlib import contextmanager


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_DB = ROOT / "data" / "devharness.db"


class Database:

    def __init__(self, path=None):

        self.path = Path(path or DEFAULT_DB)

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.initialize()

    @contextmanager
    def connect(self):

        connection = sqlite3.connect(
            self.path,
            timeout=10,
        )

        connection.row_factory = sqlite3.Row

        connection.execute(
            "PRAGMA foreign_keys = ON"
        )

        try:
            yield connection
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def initialize(self):

        with self.connect() as connection:

            connection.execute(
                "PRAGMA journal_mode = WAL"
            )

            connection.executescript("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    task TEXT NOT NULL,
                    status TEXT NOT NULL,
                    state_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    content TEXT NOT NULL,
                    embedding TEXT,
                    embedding_model TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(session_id)
                        REFERENCES sessions(id)
                        ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS code_chunks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    path TEXT NOT NULL,
                    chunk_index INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    content_hash TEXT NOT NULL,
                    embedding TEXT NOT NULL,
                    embedding_model TEXT NOT NULL,
                    UNIQUE(path, chunk_index)
                );

                CREATE INDEX IF NOT EXISTS
                    idx_sessions_updated
                    ON sessions(updated_at);

                CREATE INDEX IF NOT EXISTS
                    idx_memory_session
                    ON memories(session_id);
            """)
