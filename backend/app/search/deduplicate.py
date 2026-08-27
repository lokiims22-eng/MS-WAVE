from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
import re
from app.models.search import SearchResult

TRACKING = {'utm_source','utm_medium','utm_campaign','utm_term','utm_content','gclid','fbclid','ref','ref_src'}

def normalize_url(url: str) -> str:
    try:
        p = urlsplit(url)
        q = [(k,v) for k,v in parse_qsl(p.query, keep_blank_values=True) if k.lower() not in TRACKING]
        path = p.path.rstrip('/') or '/'
        return urlunsplit((p.scheme.lower(), p.netloc.lower(), path, urlencode(q), ''))
    except Exception:
        return url

def key(item: SearchResult) -> str:
    return normalize_url(item.url)

def deduplicate(items: list[SearchResult]) -> tuple[list[SearchResult], int]:
    seen: dict[str, SearchResult] = {}
    removed = 0
    for item in items:
        k = key(item)
        if k in seen:
            seen[k].metadata['providers'] = sorted(set(seen[k].metadata.get('providers', [seen[k].source]) + [item.source]))
            removed += 1
            continue
        item.metadata.setdefault('providers', [item.source])
        seen[k] = item
    return list(seen.values()), removed
