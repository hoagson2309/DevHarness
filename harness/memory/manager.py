
import json

from harness.memory.database import Database
from harness.memory.repository import SessionRepository
from harness.memory.embeddings import EmbeddingProvider
from harness.memory.semantic import SemanticMemory
from harness.memory.indexer import WorkspaceIndexer


class MemoryManager:

    def __init__(
        self,
        database=None,
        embeddings=None,
    ):

        self.database = (
            database or Database()
        )

        self.embeddings = (
            embeddings or EmbeddingProvider()
        )

        self.sessions = SessionRepository(
            self.database
        )

        self.semantic = SemanticMemory(
            self.database,
            self.embeddings,
        )

        self.indexer = WorkspaceIndexer(
            self.database,
            self.embeddings,
        )

    def save_state(self, state):

        self.sessions.save(state)

    def remember(self, state):

        self.sessions.save(state)

        content = (
            f"Task: {state.task[:1500]}\n"
            f"Status: {state.status.value}\n"
            f"Verification passed: "
            f"{state.verification_passed}\n"
            f"Outcome: "
            f"{state.final_response[:2000]}"
        )

        self.semantic.add(
            state.session_id,
            content,
        )

    def retrieve(self, task):

        memories = []
        code = []

        try:
            memories = self.semantic.search(
                task,
                limit=3,
            )

        except Exception as error:

            print(
                "[Memory] Historical retrieval "
                f"unavailable: {type(error).__name__}"
            )

        try:
            code = self.indexer.search(
                task,
                limit=3,
            )

        except Exception as error:

            print(
                "[Memory] Code retrieval "
                f"unavailable: {type(error).__name__}"
            )

        payload = {
            "historical_experiences": memories,
            "relevant_source_code": code,
        }

        return json.dumps(
            payload,
            ensure_ascii=False,
            indent=2,
        )
