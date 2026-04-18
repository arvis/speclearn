from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class PhaseTemplate:
    number: int
    name: str
    description: str
    tasks: list[str]
    owasp_checks: list[str]
    done_criteria: list[str]
    suggested_prompt: str
    learn_content: str


class StackError(Exception):
    pass


class BaseStack(ABC):
    name: str
    phase_count: int

    @abstractmethod
    def get_rules(self) -> str: ...

    @abstractmethod
    def get_phases(self) -> list[PhaseTemplate]: ...

    @abstractmethod
    def get_learn_content(self, phase_num: int) -> str: ...
