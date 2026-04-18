from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import ClassVar, Literal

from speclearn.config import IntentType
from speclearn.providers.base import BaseProvider

Verdict = Literal["cleared", "challenged", "blocked"]


@dataclass
class RoleResult:
    role_name: str
    verdict: Verdict
    questions_asked: list[str] = field(default_factory=lambda: [])
    answers_received: list[str] = field(default_factory=lambda: [])
    summary: str = ""
    concerns: list[str] = field(default_factory=lambda: [])


def parse_verdict(response: str) -> Verdict:
    for line in response.splitlines():
        word = line.strip().upper()
        if word == "BLOCKED":
            return "blocked"
        if word == "CHALLENGED":
            return "challenged"
        if word == "CLEARED":
            return "cleared"
    return "cleared"


class BaseRole(ABC):
    name: ClassVar[str]
    description: ClassVar[str]
    intent_applicability: ClassVar[list[IntentType]]

    @abstractmethod
    def run(
        self,
        idea_text: str,
        previous_results: list[RoleResult],
        provider: BaseProvider,
    ) -> RoleResult: ...
