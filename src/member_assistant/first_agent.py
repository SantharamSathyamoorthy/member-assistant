import asyncio
from dataclasses import dataclass

from agents import (
    Agent,
    Runner,
    OpenAIChatCompletionsModel,
    set_tracing_disabled,
    function_tool,
    set_default_openai_key,
    RunContextWrapper,
)
from openai import AsyncOpenAI
from pydantic import BaseModel


from member_assistant.config import settings

set_default_openai_key(settings.openai_api_key.get_secret_value())


class Plan(BaseModel):
    name: str
    deductible: int


@dataclass
class MemberContext:
    member_id: str


class Claim(BaseModel):
    claim_id: str
    amount: float
    status: str
    member_id: str


CLAIMS = {
    "C100": Claim(member_id="M001", claim_id="C100", amount=1200.0, status="approved"),
    "C101": Claim(member_id="M002", claim_id="C101", amount=300.0, status="pending"),
}

PLANS = {
    "M001": Plan(name="Gold plan", deductible=500),
    "M002": Plan(name="Silver plan", deductible=1500),
}


@function_tool
def get_plan(ctx: RunContextWrapper[MemberContext]) -> str:
    """Get the health plan for the signed-in member.

    Args:
        ctx: The run context containing the member's ID.
    """
    print(f"[tool called: {ctx.context.member_id}]")
    plans = PLANS.get(ctx.context.member_id)
    if plans is None:
        return "Member not found"
    return plans.model_dump_json()


@function_tool
def get_claim(ctx: RunContextWrapper[MemberContext], claim_id: str) -> str:
    """Get the claim details for a claim.

    Args:
        claim_id: The claim's ID, for example C100.
    """
    print(f"[tool called: {claim_id}]")
    member_id = ctx.context.member_id

    claim = CLAIMS.get(claim_id)
    if claim is None or claim.member_id != member_id:
        return "Claim not found"
    return claim.model_dump_json()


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
        "Use get_plan for any question about a member's plan. "
        "Use get_claim for any question about a claim. "
        "The member is already signed in. Never ask for a member ID. If a claim is not found, ask them to check the claim ID."
        "Never guess plan details."
    ),
    model=model,
    tools=[get_plan, get_claim],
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
