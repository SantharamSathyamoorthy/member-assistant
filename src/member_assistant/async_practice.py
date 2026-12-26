import asyncio
import time


async def fetch(name: str, seconds: int) -> str:
    print(f"start {name}")
    await asyncio.sleep(seconds)  # pretends to be a slow API call
    print(f"end {name}")
    return f"{name} data"


async def main() -> None:
    start = time.perf_counter()
    member = await fetch("member", 2)
    assistant = await fetch("assistant", 2)
    print(f"One by one: {time.perf_counter() - start:.1f}s")

    start = time.perf_counter()
    await asyncio.gather(
        fetch("member", 2), 
        fetch("assistant", 2)
        )
    print(f"Together: {time.perf_counter() - start:.1f}s")


if __name__ == "__main__":
    asyncio.run(main())