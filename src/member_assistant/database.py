from sqlmodel import Field, Session, SQLModel, create_engine, select

engine = create_engine("sqlite:///insurer.db")


class Member(SQLModel, table=True):
    member_id: str = Field(primary_key=True)
    plan_name: str
    deductible: int


# TODO 1: Claim table: claim_id (primary key), amount, status, and
# member_id: str = Field(foreign_key="member.member_id")
class Claim(SQLModel, table=True):
    claim_id: str = Field(primary_key=True)
    amount: float
    status: str
    member_id: str = Field(foreign_key="member.member_id")


def seed() -> None:
    SQLModel.metadata.create_all(engine)  # creates missing tables
    with Session(engine) as session:
        if session.get(Member, "M001"):
            print("Already seeded")
            return
        session.add(Member(member_id="M001", plan_name="Gold plan", deductible=500))
        session.add(Member(member_id="M002", plan_name="Silver plan", deductible=1500))
        session.add(Member(member_id="M003", plan_name="Bronze plan", deductible=3000))
        session.add(
            Claim(claim_id="C100", amount=1200.0, status="approved", member_id="M001")
        )
        session.add(
            Claim(claim_id="C101", amount=300.0, status="pending", member_id="M002")
        )
        session.commit()
        print("Database seeded")


if __name__ == "__main__":
    seed()
    with Session(engine) as session:
        for claim in session.exec(select(Claim)).all():
            print(claim)
