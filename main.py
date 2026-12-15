
from harness.agent import Agent
from harness.providers.openai_provider import (
    OpenAIProvider,
)


def show_help():

    print("""
Available commands:

help     - Show available commands
status   - Show latest execution state
resume   - Recover the previous task
exit     - Exit DevHarness

Enter any other text to start an AI task.
""")


def show_status(agent):

    state = agent.checkpoint.load()

    if state is None:
        print("No execution history found.")
        return

    print("\n--- Latest execution ---")
    print(f"Session: {state.session_id}")
    print(f"Task: {state.task}")
    print(f"Status: {state.status.value}")
    print(f"Iterations: {state.iteration}")
    print(f"Tool calls: {state.tool_calls}")
    print(f"Tokens: {state.total_tokens}")
    print(f"Errors: {state.errors}")
    print(
        f"Verified: "
        f"{state.verification_passed}"
    )


def main():

    provider = OpenAIProvider()
    agent = Agent(provider)

    print("=" * 45)
    print("DevHarness v0.6")
    print("Intelligent LLM Agent Harness")
    print("=" * 45)
    print("Type 'help' for available commands.\n")

    while True:

        try:
            task = input("You > ").strip()

            if not task:
                continue

            command = task.lower()

            if command == "exit":
                print("Goodbye!")
                break

            elif command == "help":
                show_help()

            elif command == "status":
                show_status(agent)

            elif command == "resume":
                result = agent.resume()
                print(f"\nAgent > {result}\n")

            else:
                result = agent.run(task)
                print(f"\nAgent > {result}\n")

        except KeyboardInterrupt:
            print("\nExiting DevHarness.")
            break

        except EOFError:
            break

        except Exception as error:
            print(f"\nError: {error}")


if __name__ == "__main__":
    main()
