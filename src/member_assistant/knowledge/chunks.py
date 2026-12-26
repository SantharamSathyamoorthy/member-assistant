from dataclasses import dataclass
from pathlib import Path

POLICIES_DIR = Path(__file__).parent / "policies"


@dataclass
class Chunk:
    plan: str
    section: str
    text: str


def split_policy(document: str) -> list[Chunk]:
    title, *sections = document.split("\n## ")
    plan = title.strip().removeprefix("# ")

    chunks = []
    for part in sections:
        heading, body = part.split("\n", 1)
        text = f"{plan} - {heading.strip()}\n{body.strip()}"
        chunks.append(Chunk(text=text,plan=plan,section=heading.strip()))
    return chunks


def load_chunks() -> list[Chunk]:
    chunks = []
    for path in sorted(POLICIES_DIR.glob("*.md")):
        with open(path, "r", encoding="utf-8") as f:
            document = f.read()
        chunks.extend(split_policy(document))
    return chunks


if __name__ == "__main__":
    for chunk in load_chunks():
        print(chunk.text)
        print("---")