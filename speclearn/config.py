from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

import yaml

IntentType = Literal["product", "portfolio", "learning", "fun"]
StackType = Literal["fastapi", "django"]
ProviderType = Literal["claude", "ollama"]

CURRENT_SCHEMA_VERSION = 1


@dataclass
class SpeclearnConfig:
    stack: StackType
    provider: ProviderType
    intent: IntentType
    learn_mode: bool = False
    lean_mode: bool = False
    schema_version: int = CURRENT_SCHEMA_VERSION


class ConfigError(Exception):
    pass


def load_config(path: Path) -> SpeclearnConfig:
    if not path.exists():
        raise ConfigError(f"Config file not found: {path}. Run speclearn init.")
    with path.open() as f:
        data: dict[str, object] = yaml.safe_load(f) or {}
    version = data.get("schema_version", CURRENT_SCHEMA_VERSION)
    if version != CURRENT_SCHEMA_VERSION:
        raise ConfigError("Schema version mismatch. Run speclearn init to regenerate.")
    return SpeclearnConfig(
        stack=data["stack"],  # type: ignore[arg-type]
        provider=data["provider"],  # type: ignore[arg-type]
        intent=data["intent"],  # type: ignore[arg-type]
        learn_mode=bool(data.get("learn_mode", False)),
        lean_mode=bool(data.get("lean_mode", False)),
        schema_version=int(version),  # type: ignore[arg-type]
    )


def save_config(config: SpeclearnConfig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        yaml.safe_dump(asdict(config), f)


def config_exists(path: Path) -> bool:
    return path.exists()
