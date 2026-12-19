from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class Generation:
    content: dict[str, Any]
    provider: str
    latency_ms: int = 0
    cost: float = 0.0


class LLMProvider(ABC):
    @abstractmethod
    def generate(self, text: str, timeout: int = 20) -> Generation: ...
