import asyncio

from agents import Runner, SQLiteSession

from member_assistant.assistant.team import manager_agent
from member_assistant.assistant.tools import MemberContext
from member_assistant.config import settings


async def main() -> None:
    context = MemberContext(member_id="M001")
    session = SQLiteSession("M001-chat")
    print(f"Model: {'Ollama' if settings.use_ollama else 'OpenAI'}")

    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"", "exit"}:
            break
        result = await Runner.run(
            manager_agent, question, context=context, session=session
        )
        print(f"Agent: {result.final_output}")


if __name__ == "__main__":
    asyncio.run(main())
