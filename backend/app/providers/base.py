from abc import ABC, abstractmethod
from typing import Any
from app.models.search import ProviderResponse

class Provider(ABC):
    name: str
    categories: set[str] = {'all'}

    @abstractmethod
    async def search(self, query: str, category: str = 'all') -> ProviderResponse:
        raise NotImplementedError


def result(**kwargs: Any) -> dict[str, Any]:
    return kwargs
