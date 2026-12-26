from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Mock Insurer API")


class Plan(BaseModel):
    name: str
    deductible: int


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
    "M003": Plan(name="Bronze plan", deductible=3000),
}


@app.get("/members/{member_id}/plan")
async def read_plan(member_id: str) -> Plan:
    plan = PLANS.get(member_id)
    if plan is None:
        raise HTTPException(status_code=404, detail="Member not found")
    return plan


@app.get("/members/{member_id}/claims/{claim_id}")
async def read_claim(member_id: str, claim_id: str) -> Claim:
    claim = CLAIMS.get(claim_id)
    if claim is None or claim.member_id != member_id:
        raise HTTPException(status_code=404, detail="Claim not found")
    return claim


@app.get("/members/{member_id}/claims")
async def read_claims(member_id: str) -> list[Claim]:
    if member_id not in PLANS:
        raise HTTPException(status_code=404, detail="Member not found")
    return [claim for claim in CLAIMS.values() if claim.member_id == member_id]
