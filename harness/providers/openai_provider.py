
from openai import OpenAI
from harness.config import Config


class OpenAIProvider:

    def __init__(self):
        self.client = OpenAI(
            base_url="http://localhost:11434/v1/",
            api_key="ollama"
        )

        self.model = "devharness-model"

    def generate(self, messages, tools=None):
        return self.client.responses.create(
            model=self.model,
            input=messages,
            tools=tools or [],
            max_output_tokens=Config.MAX_OUTPUT_TOKENS
        )
