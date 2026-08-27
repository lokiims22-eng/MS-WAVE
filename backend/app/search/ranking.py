import re
from app.models.search import SearchResult

def score(query: str, item: SearchResult) -> float:
    q = set(re.findall(r'[a-z0-9]+', query.lower()))
    title = set(re.findall(r'[a-z0-9]+', item.title.lower()))
    desc = set(re.findall(r'[a-z0-9]+', item.description.lower()))
    if not q: return 0
    title_hit = len(q & title) / len(q)
    desc_hit = len(q & desc) / len(q)
    freshness = 0.0 if not item.publishedAt else 0.08
    provider_bonus = min(len(item.metadata.get('providers', [item.source])) * 0.05, 0.2)
    return round(title_hit * 0.58 + desc_hit * 0.22 + freshness + provider_bonus, 4)

def rank(query: str, items: list[SearchResult]) -> list[SearchResult]:
    for item in items:
        item.score = score(query, item)
    return sorted(items, key=lambda x: x.score, reverse=True)
