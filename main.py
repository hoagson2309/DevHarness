
import json

from harness.agent import Agent
from harness.providers.openai_provider import (
    OpenAIProvider,
)


def show_help():

    print("""
Available commands:

help                  Show available commands
status                Show latest execution state
sessions              List previous sessions
session <id>          Inspect a specific session
resume                Recover latest task
resume <id>           Recover an older task
index                 Index workspace source code
memory <query>        Search historical memory
search <query>        Semantic source-code search
exit                  Exit DevHarness

Enter any other text to start an AI task.
""")


def show_status(agent):

    state = agent.checkpoint.load()

    if state is None:

        print("No execution history found.")
        return

    print_state(state)


def print_state(state):

    print("\n--- Execution state ---")
    print(f"Session: {state.session_id}")
    print(f"Task: {state.task}")
    print(f"Status: {state.status.value}")
    print(f"Iterations: {state.iteration}")
    print(f"Tool calls: {state.tool_calls}")
    print(f"Tokens: {state.total_tokens}")
    print(f"Errors: {state.errors}")
    print(
        f"Verified: {state.verification_passed}"
    )


def show_sessions(agent):

    sessions = agent.memory.sessions.list(
        limit=20
    )

    if not sessions:

        print("No saved sessions.")
        return

    print("\n--- Previous sessions ---")

    for session in sessions:

        print(
            f"\nID: {session['id']}"
        )

        print(
            f"Task: {session['task'][:100]}"
        )

        print(
            f"Status: {session['status']}"
        )

        print(
            f"Updated: {session['updated_at']}"
        )


def show_session(agent, session_id):

    state = agent.memory.sessions.get(
        session_id
    )

    if state is None:

        print("Session not found.")
        return

    print(json.dumps(
        state.to_dict(),
        indent=2,
        ensure_ascii=False,
    ))


def search_memory(agent, query):

    results = agent.memory.semantic.search(
        query
    )

    if not results:

        print("No relevant memories found.")
        return

    for result in results:

        print("\n--- Retrieved memory ---")

        print(
            f"Session: {result['session_id']}"
        )

        print(
            f"Similarity: {result['score']:.3f}"
        )

        print(result["content"])


def search_workspace(agent, query):

    results = agent.memory.indexer.search(
        query
    )

    if not results:

        print(
            "No relevant source code found. "
            "Run 'index' first."
        )

        return

    for result in results:

        print("\n--- Source-code result ---")
        print(f"Path: {result['path']}")

        print(
            f"Chunk: {result['chunk_index']}"
        )

        print(
            f"Similarity: {result['score']:.3f}"
        )

        print(result["content"])


def main():

    provider = OpenAIProvider()
    agent = Agent(provider)

    print("=" * 50)
    print("DevHarness v0.7")
    print("Persistent Memory & Context Engineering")
    print("=" * 50)

    print("Type 'help' for available commands.\n")

    while True:

        try:
            task = input("You > ").strip()

            if not task:
                continue

            parts = task.split(maxsplit=1)

            command = parts[0].lower()

            argument = (
                parts[1] if len(parts) > 1
                else ""
            )

            if command == "exit" and not argument:

                print("Goodbye!")
                break

            elif command == "help" and not argument:

                show_help()

            elif command == "status" and not argument:

                show_status(agent)

            elif command == "sessions" and not argument:

                show_sessions(agent)

            elif command == "session" and argument:

                show_session(agent, argument)

            elif command == "resume":

                result = agent.resume(
                    argument or None
                )

                print(f"\nAgent > {result}\n")

            elif command == "index" and not argument:

                print(
                    "[Index] Indexing workspace..."
                )

                result = (
                    agent.memory.indexer.index()
                )

                print(
                    f"Indexed: {result['indexed']}"
                )

                print(
                    f"Unchanged: {result['unchanged']}"
                )

            elif command == "memory" and argument:

                search_memory(agent, argument)

            elif command == "search" and argument:

                search_workspace(agent, argument)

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
