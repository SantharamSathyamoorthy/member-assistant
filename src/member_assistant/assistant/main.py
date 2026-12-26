import asyncio

from agents import (
    Agent,
    OpenAIChatCompletionsModel,
    Runner,
    set_default_openai_key,
    set_tracing_disabled,
)
from openai import AsyncOpenAI

from member_assistant.assistant.tools import (
    MemberContext,
    get_claim,
    get_plan,
    list_claims,
)
from member_assistant.config import settings

set_default_openai_key(settings.openai_api_key.get_secret_value())


model = None
if settings.use_ollama:
    set_tracing_disabled(True)
    model = OpenAIChatCompletionsModel(
        model="llama3.2",
        openai_client=AsyncOpenAI(
            base_url="http://localhost:11434/v1", api_key="ollama"
        ),
    )

agent = Agent[MemberContext](
    name="Member agent",
    instructions=(
        "You are a member assistant for a health insurer. "
        "The member is already signed in. Never ask for a member ID. "
        "Use get_plan for questions about their plan. "
        "Use list_claims when they ask about all their claims. "
        "Use get_claim when they give a claim ID. "
        "If a claim is not found, ask them to check the claim ID. "
        "If the system is unavailable, say only that and suggest trying later. "
        "Never guess plan or claim details."
    ),
    model=model,
    tools=[get_plan, list_claims, get_claim],
)


async def main() -> None:
    context = MemberContext(member_id="M001")
    print(f"Model: {'Ollama' if settings.use_ollama else 'OpenAI'}")

    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"", "exit"}:
            break
        result = await Runner.run(agent, question, context=context)
        print(f"Agent: {result.final_output}")


if __name__ == "__main__":
    asyncio.run(main())
