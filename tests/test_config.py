from pathlib import Path

import pytest

from speclearn.config import (
    ConfigError,
    SpeclearnConfig,
    config_exists,
    load_config,
    save_config,
)


def test_load_config_missing_file_raises_config_error(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="not found"):
        load_config(tmp_path / "missing.yml")


def test_load_config_wrong_schema_version_raises_with_hint(
    tmp_path: Path,
) -> None:
    f = tmp_path / "config.yml"
    f.write_text("schema_version: 99\nstack: fastapi\nprovider: claude\nintent: product\n")
    with pytest.raises(ConfigError, match="speclearn init"):
        load_config(f)


def test_save_and_load_roundtrip(tmp_path: Path) -> None:
    config = SpeclearnConfig(stack="fastapi", provider="claude", intent="product")
    path = tmp_path / "config.yml"
    save_config(config, path)
    loaded = load_config(path)
    assert loaded == config


def test_config_exists_false_when_missing(tmp_path: Path) -> None:
    assert config_exists(tmp_path / "nope.yml") is False


def test_config_exists_true_when_present(tmp_path: Path) -> None:
    f = tmp_path / "config.yml"
    f.write_text("")
    assert config_exists(f) is True


def test_save_config_creates_parent_directories(tmp_path: Path) -> None:
    path = tmp_path / "deep" / "nested" / "config.yml"
    config = SpeclearnConfig(stack="fastapi", provider="claude", intent="fun")
    save_config(config, path)
    assert path.exists()


def test_learn_mode_and_lean_mode_roundtrip(tmp_path: Path) -> None:
    config = SpeclearnConfig(
        stack="fastapi",
        provider="claude",
        intent="learning",
        learn_mode=True,
        lean_mode=False,
    )
    path = tmp_path / "config.yml"
    save_config(config, path)
    loaded = load_config(path)
    assert loaded.learn_mode is True
    assert loaded.lean_mode is False
