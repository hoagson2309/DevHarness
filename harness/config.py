import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    API_KEY = os.getenv("OPENAI_API_KEY")
    MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    MAX_ITERATIONS = 15
    MAX_OUTPUT_TOKENS = 4096

    MAX_TOTAL_TOKENS = 100_000
    MAX_TOOL_CALLS = 50
    MAX_RUNTIME_SECONDS = 900

    MAX_RETRIES = 2
    RETRY_BASE_DELAY = 2

    MAX_CONTEXT_CHARS = 32_000
    
    
    EMBEDDING_MODEL = "nomic-embed-text"
    OLLAMA_URL = "http://localhost:11434"

    MEMORY_TOP_K = 3
    MEMORY_MIN_SIMILARITY = 0.45

    MAX_INDEX_FILES = 100
    CODE_CHUNK_SIZE = 1500
    CODE_CHUNK_OVERLAP = 200

    CONTEXT_KEEP_RECENT = 6
