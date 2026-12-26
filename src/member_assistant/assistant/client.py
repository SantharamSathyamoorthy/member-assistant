import httpx

from member_assistant.config import settings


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
