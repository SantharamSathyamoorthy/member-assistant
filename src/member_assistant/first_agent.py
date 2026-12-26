import asyncio

from agents import Agent, Runner, function_tool, set_default_openai_key

from member_assistant.config import settings

set_default_openai_key(settings.openai_api_key.get_secret_value())

PLANS = {
    "M001": "Gold plan, $500 deductible",
    "M002": "Silver plan, $1500 deductible",
}


@function_tool
def get_plan(member_id: str) -> str:
    """Get the health plan for a member.

    Args:
        member_id: The member's ID, for example M001.
    """
    print(f"[tool called: {member_id}]")
    return PLANS.get(member_id, "Member not found")
    # TODO 1: return the plan, or "Member not found" if the ID isn't in PLANS


agent = Agent(
    name="Member agent",
    instructions=(
        "You are a member assistant for a health insurer. "
        "Use get_plan for any question about a member's plan. "
        "If the member is not found, say so and ask them to check the ID. "
        "Never guess plan details."
    ),
    tools=[get_plan],
)


async def main() -> None:
    question1 = "What plan is member M001 on?"
    question2 = "What plan is member M999 on?"
    question3 = "What is a deductible?"
    result = await asyncio.gather(
        Runner.run(agent, question1),
        Runner.run(agent, question2),
        Runner.run(agent, question3),
    )
    for r in result:
        print(r.final_output)


if __name__ == "__main__":
    asyncio.run(main())
