import httpx
from app.config import settings

HEADERS = {'User-Agent': 'MS-WAVE/3.0 (+https://github.com/lokiims22-eng/Ms_Wave)'}

async def get_json(url: str, params=None, headers=None):
    merged = {**HEADERS, **(headers or {})}
    async with httpx.AsyncClient(timeout=settings.provider_timeout_seconds, follow_redirects=True, headers=merged) as client:
        r = await client.get(url, params=params)
        r.raise_for_status()
        return r.json()

async def get_text(url: str, params=None, headers=None):
    merged = {**HEADERS, **(headers or {})}
    async with httpx.AsyncClient(timeout=settings.provider_timeout_seconds, follow_redirects=True, headers=merged) as client:
        r = await client.get(url, params=params)
        r.raise_for_status()
        return r.text
