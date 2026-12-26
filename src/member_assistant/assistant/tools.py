from dataclasses import dataclass
from urllib.parse import quote

from agents import RunContextWrapper, function_tool

from member_assistant.assistant.client import call_api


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
