import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    API_KEY = os.getenv("OPENAI_API_KEY")
    MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    MAX_ITERATIONS = 10
    MAX_OUTPUT_TOKENS = 2048