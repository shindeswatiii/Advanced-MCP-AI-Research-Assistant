
import asyncio
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from agents.agents import run_agent


async def main():

    print("=" * 55)
    print("ADVANCED MCP AI RESEARCH ASSISTANT")
    print("=" * 55)

    while True:

        question = input(
            "\nEnter your question (type exit to stop): "
        )

        if question.lower().strip() in ["exit", "quit"]:
            print("Goodbye!")
            break

        if not question.strip():
            continue

        try:
            answer = await run_agent(question)

            print("\nAI ASSISTANT RESPONSE:")
            print("-" * 55)
            print(answer)

        except Exception as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    asyncio.run(main())
