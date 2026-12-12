
from harness.agent import Agent
from harness.providers.openai_provider import OpenAIProvider


def main():
    provider = OpenAIProvider()
    agent = Agent(provider)

    print("DevHarness v0.5")
    print("Type 'exit' to quit.\n")

    while True:
        task = input("You > ")

        if task.lower() == "exit":
            break

        if not task.strip():
            continue

        try:
            result = agent.run(task)
            print(f"\nAgent > {result}\n")

        except Exception as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
