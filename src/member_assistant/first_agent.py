import asyncio
from dataclasses import dataclass
from urllib.parse import quote

import httpx
from agents import (
    Agent,
    OpenAIChatCompletionsModel,
    RunContextWrapper,
    Runner,
    function_tool,
    set_default_openai_key,
    set_tracing_disabled,
)
from openai import AsyncOpenAI

from member_assistant.config import settings

set_default_openai_key(settings.openai_api_key.get_secret_value())


async def call_api(path: str) -> str:
    try:
        async with httpx.AsyncClient(
            base_url=settings.insurer_api_url, timeout=10
        ) as client:
            response = await client.get(path)
            if response.status_code == 404:
                return response.json()["detail"]
            response.raise_for_status()  # other failures become exceptions
            return response.text
    except httpx.HTTPError:
        return "The insurer system is unavailable. Ask the member to try again later."


@dataclass
class MemberContext:
    member_id: str


@function_tool
async def get_plan(ctx: RunContextWrapper[MemberContext]) -> str:
    """Get the health plan for the signed-in member."""
    print("[tool called: get_plan]")
    return await call_api(f"/members/{ctx.context.member_id}/plan")


@function_tool
async def list_claims(ctx: RunContextWrapper[MemberContext]) -> str:
    """List all claims belonging to the signed-in member."""
    print("[tool called: list_claims]")
    return await call_api(f"/members/{ctx.context.member_id}/claims")


@function_tool
async def get_claim(ctx: RunContextWrapper[MemberContext], claim_id: str) -> str:
    """Get one claim belonging to the signed-in member.

    Args:
        claim_id: The claim's ID, for example C100.
    """
    print(f"[tool called: get_claim {claim_id}]")
    safe_id = quote(claim_id, safe="")
    return await call_api(f"/members/{ctx.context.member_id}/claims/{safe_id}")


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
