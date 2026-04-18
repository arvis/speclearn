from abc import ABC, abstractmethod


class ProviderError(Exception):
    pass


class BaseProvider(ABC):
    @abstractmethod
    def generate(
        self,
        prompt: str,
        system: str = "",
        max_tokens: int = 4096,
    ) -> str: ...

    @abstractmethod
    def estimate_tokens(self, text: str) -> int: ...
