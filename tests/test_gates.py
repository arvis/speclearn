from pathlib import Path

from speclearn.guards.gates import (
    GATE_RULES,
    build_settings_json,
    get_safety_level,
    update_gitignore,
)


def test_build_settings_json_strict_includes_filesystem_deny() -> None:
    result = build_settings_json(GATE_RULES, "product")
    deny = result["permissions"]["deny"]
    assert any("rm -rf" in d for d in deny)


def test_build_settings_json_strict_includes_git_deny() -> None:
    result = build_settings_json(GATE_RULES, "product")
    deny = result["permissions"]["deny"]
    assert any("force" in d for d in deny)


def test_build_settings_json_strict_includes_database_deny() -> None:
    result = build_settings_json(GATE_RULES, "product")
    deny = result["permissions"]["deny"]
    assert any("TRUNCATE" in d for d in deny)


def test_build_settings_json_minimal_only_filesystem() -> None:
    result = build_settings_json(GATE_RULES, "fun")
    deny = result["permissions"]["deny"]
    assert any("rm -rf" in d for d in deny)
    assert not any("force" in d for d in deny)
    assert not any("TRUNCATE" in d for d in deny)


def test_build_settings_json_is_valid_json() -> None:
    import json

    result = build_settings_json(GATE_RULES, "product")
    serialised = json.dumps(result)
    reparsed = json.loads(serialised)
    assert reparsed == result


def test_build_settings_json_deny_entries_use_bash_prefix() -> None:
    result = build_settings_json(GATE_RULES, "product")
    for entry in result["permissions"]["deny"]:
        assert entry.startswith("Bash(")


def test_get_safety_level_product_is_strict() -> None:
    assert get_safety_level("product") == "strict"


def test_get_safety_level_portfolio_is_strict() -> None:
    assert get_safety_level("portfolio") == "strict"


def test_get_safety_level_learning_is_moderate() -> None:
    assert get_safety_level("learning") == "moderate"


def test_get_safety_level_fun_is_minimal() -> None:
    assert get_safety_level("fun") == "minimal"


def test_update_gitignore_adds_env_entries(tmp_path: Path) -> None:
    update_gitignore(tmp_path)
    content = (tmp_path / ".gitignore").read_text()
    assert ".env" in content
    assert ".env.local" in content


def test_update_gitignore_does_not_duplicate(tmp_path: Path) -> None:
    gitignore = tmp_path / ".gitignore"
    gitignore.write_text(".env\n.env.local\n")
    update_gitignore(tmp_path)
    content = gitignore.read_text()
    assert content.count(".env\n") == 1


def test_update_gitignore_appends_to_existing(tmp_path: Path) -> None:
    gitignore = tmp_path / ".gitignore"
    gitignore.write_text("__pycache__/\n*.pyc\n")
    update_gitignore(tmp_path)
    content = gitignore.read_text()
    assert "__pycache__/" in content
    assert ".env" in content
