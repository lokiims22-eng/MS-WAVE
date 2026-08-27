import asyncio, time
from app.config import settings
from app.models.search import ProviderResponse, SearchResult
from app.search.deduplicate import deduplicate
from app.search.ranking import rank

async def run_search(query: str, category: str, providers):
    selected = [p for p in providers if category == 'all' or category in p.categories or 'all' in p.categories]
    async def one(p):
        started = time.perf_counter()
        try:
            result = await asyncio.wait_for(p.search(query, category), settings.provider_timeout_seconds)
            result.elapsedMs = int((time.perf_counter()-started)*1000)
            return result
        except Exception as exc:
            return ProviderResponse(provider=p.name, success=False, error='Provider temporarily unavailable.', elapsedMs=int((time.perf_counter()-started)*1000))
    responses = await asyncio.gather(*(one(p) for p in selected))
    raw: list[SearchResult] = [r for response in responses if response.success for r in response.results]
    unique, removed = deduplicate(raw)
    ranked = rank(query, unique)[:settings.search_result_limit]
    statuses = [{'provider': r.provider, 'success': r.success, 'elapsedMs': r.elapsedMs, 'error': r.error, 'results': len(r.results)} for r in responses]
    return ranked, removed, statuses, len(raw)
