from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select

from member_assistant.insurer.database import Claim, Member, engine

app = FastAPI(title="Mock Insurer API")


class Plan(BaseModel):
    name: str
    deductible: int


def get_session():
    with Session(engine) as session:
        yield session  # the route runs here, then the session closes


SessionDep = Annotated[Session, Depends(get_session)]


@app.get("/members/{member_id}/plan")
def read_plan(member_id: str, session: SessionDep) -> Plan:
    member = session.get(Member, member_id)
    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    return Plan(name=member.plan_name, deductible=member.deductible)


@app.get("/members/{member_id}/claims/{claim_id}")
def read_claim(member_id: str, claim_id: str, session: SessionDep) -> Claim:
    claim = session.get(Claim, claim_id)
    if claim is None or claim.member_id != member_id:
        raise HTTPException(status_code=404, detail="Claim not found")
    return claim


@app.get("/members/{member_id}/claims")
def read_claims(member_id: str, session: SessionDep) -> list[Claim]:
    if not session.get(Member, member_id):
        raise HTTPException(status_code=404, detail="Member not found")
    return session.exec(select(Claim).where(Claim.member_id == member_id)).all()
