import asyncio

from agents import Runner

from member_assistant.assistant.team import triage_agent,manager_agent
from member_assistant.assistant.tools import MemberContext
from member_assistant.config import settings


async def main() -> None:
    context = MemberContext(member_id="M001")
    print(f"Model: {'Ollama' if settings.use_ollama else 'OpenAI'}")

    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"", "exit"}:
            break
        result = await Runner.run(manager_agent, question, context=context)
        print(f"Agent: {result.final_output}")


if __name__ == "__main__":
    asyncio.run(main())
