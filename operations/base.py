"""Shared types for command operations."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class OperationResponse:
    answer: str
    realtime: bool = False
    sources: List[Dict[str, str]] = field(default_factory=list)


class Operation(ABC):
    """A command handler that can return a response without the LLM."""

    @abstractmethod
    def can_handle(self, question: str) -> bool:
        """Return True when this operation owns the given question."""

    @abstractmethod
    def execute(self, question: str) -> OperationResponse:
        """Generate the operation-specific response."""
