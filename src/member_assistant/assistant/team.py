from agents import (
    Agent,
    OpenAIChatCompletionsModel,
    handoff,
    set_default_openai_key,
    set_tracing_disabled,
)
from agents.extensions import handoff_filters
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
        model="qwen3:4b-instruct",
        openai_client=AsyncOpenAI(
            base_url="http://localhost:11434/v1", api_key="ollama"
        ),
    )


SHARED_RULES = (
    "The transfer is complete: you are now speaking directly to the member. "
    "Never say you will transfer them. "
    "The member is already signed in. Never ask for a member ID. "
    "If the system is unavailable, say only that and suggest trying later. "
    "Never guess details."
)


member_agent = Agent[MemberContext](
    name="Member agent",
    handoff_description="Answers questions about the member's plan and deductible.",
    instructions=(
        "You are the Member agent for a health insurer. "
        "Always call get_plan before answering a plan question. "
        f"{SHARED_RULES}"
    ),
    model=model,
    tools=[get_plan],
)

claims_agent = Agent[MemberContext](
    name="Claims agent",
    handoff_description="Answers questions about the member's claims.",
    instructions=(
        "You are the Claims agent for a health insurer. "
        "Always call a tool before answering: get_claim when the member gives "
        "a claim ID, list_claims for all their claims. "
        f"{SHARED_RULES}"
    ),
    model=model,
    tools=[list_claims, get_claim],
)

triage_agent = Agent[MemberContext](
    name="Triage agent",
    instructions=(
        "You are the receptionist for a health insurer. "
        "Hand off plan questions to the Member agent. "
        "Hand off claims questions to the Claims agent. "
        "Do not answer those questions yourself."
    ),
    model=model,
    handoffs=[
        handoff(member_agent, input_filter=handoff_filters.remove_all_tools),
        handoff(claims_agent, input_filter=handoff_filters.remove_all_tools),
    ],
)


manager_agent = Agent[MemberContext](
    name="Manager agent",
    instructions=(
        "You are the assistant for a health insurer. "
        "Use ask_member_agent for plan questions and "
        "ask_claims_agent for claims questions. "
        "If the member asks about both, call both tools, "
        "then answer every part in one reply. Never guess details."
    ),
    model=model,
    tools=[
        member_agent.as_tool(
            tool_name="ask_member_agent",
            tool_description="Answers questions about the member's plan and deductible.",
        ),
        claims_agent.as_tool(
            tool_name="ask_claims_agent",
            tool_description="Answers questions about the member's claims.",
        ),
    ],
)