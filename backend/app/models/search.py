from typing import Any, Literal
from pydantic import BaseModel, Field

ResultType = Literal['web','image','video','news','science','music','map','book','weather','currency','crypto','country','space','archive','github']

class SearchResult(BaseModel):
    title: str
    url: str
    description: str = ''
    source: str
    type: ResultType = 'web'
    thumbnail: str | None = None
    publishedAt: str | None = None
    author: str | None = None
    score: float = 0
    metadata: dict[str, Any] = Field(default_factory=dict)

class ProviderResponse(BaseModel):
    results: list[SearchResult] = Field(default_factory=list)
    provider: str
    elapsedMs: int = 0
    success: bool = True
    error: str | None = None

class SearchResponse(BaseModel):
    query: str
    category: str
    results: list[SearchResult]
    sourcesQueried: int
    successfulProviders: int
    unavailableProviders: int
    resultsCollected: int
    duplicatesRemoved: int
    providerStatus: list[dict[str, Any]]
