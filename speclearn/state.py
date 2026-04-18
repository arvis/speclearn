import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class SpeclearnState:
    current_phase: int = 0
    completed_phases: list[int] = field(default_factory=lambda: [])
    guard_completed: bool = False
    guard_intent: str = ""
    plan_cleared: bool = False
    token_usage: dict[str, int] = field(default_factory=lambda: {})


class StateError(Exception):
    pass


def load_state(path: Path) -> SpeclearnState:
    if not path.exists():
        return SpeclearnState()
    try:
        data: dict[str, object] = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        raise StateError(
            f"State file corrupted: {e}. Delete .speclearn/state.json to reset."
        ) from e
    return SpeclearnState(
        current_phase=int(data.get("current_phase", 0)),  # type: ignore[arg-type]
        completed_phases=list(data.get("completed_phases", [])),  # type: ignore[arg-type]
        guard_completed=bool(data.get("guard_completed", False)),
        guard_intent=str(data.get("guard_intent", "")),
        plan_cleared=bool(data.get("plan_cleared", False)),
        token_usage=dict(data.get("token_usage", {})),  # type: ignore[arg-type]
    )


def save_state(state: SpeclearnState, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(state), indent=2))


def is_guard_complete(path: Path) -> bool:
    try:
        return load_state(path).guard_completed
    except StateError:
        return False


def is_plan_cleared(path: Path) -> bool:
    try:
        return load_state(path).plan_cleared
    except StateError:
        return False
