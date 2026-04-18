from pathlib import Path
from unittest.mock import MagicMock

from speclearn.roles.base import RoleResult, parse_verdict
from speclearn.roles.portfolio import PortfolioRole


def make_mock_provider(verdict_text: str) -> MagicMock:
    provider = MagicMock()
    provider.generate.return_value = verdict_text
    return provider


def test_portfolio_role_always_clears() -> None:
    role = PortfolioRole()
    provider = make_mock_provider("cleared")
    result = role.run("A todo app", [], provider)
    assert result.verdict == "cleared"


def test_portfolio_detects_generic_pattern() -> None:
    role = PortfolioRole()
    provider = make_mock_provider("cleared")
    result = role.run("I want to build a todo app", [], provider)
    assert len(result.concerns) > 0
    assert any("generic" in c.lower() or "todo" in c.lower() for c in result.concerns)


def test_portfolio_does_not_flag_unique_idea() -> None:
    role = PortfolioRole()
    provider = make_mock_provider("cleared")
    result = role.run("A ML pipeline for detecting code smells in Rust codebases", [], provider)
    assert result.verdict == "cleared"


def test_role_result_dataclass_defaults() -> None:
    result = RoleResult(role_name="Test", verdict="cleared")
    assert result.questions_asked == []
    assert result.concerns == []
    assert result.summary == ""


def test_role_matrix_product_has_five_roles() -> None:
    from speclearn.commands.plan import ROLE_MATRIX

    assert len(ROLE_MATRIX["product"]) == 5


def test_role_matrix_fun_has_one_role() -> None:
    from speclearn.commands.plan import ROLE_MATRIX

    assert len(ROLE_MATRIX["fun"]) == 1


def test_role_matrix_learning_skips_researcher_and_pm() -> None:
    from speclearn.commands.plan import ROLE_MATRIX
    from speclearn.roles.pm import PMRole
    from speclearn.roles.researcher import ResearcherRole

    learning_roles = ROLE_MATRIX["learning"]
    assert ResearcherRole not in [type(r) for r in [RClass() for RClass in learning_roles]]
    assert PMRole not in [type(r) for r in [RClass() for RClass in learning_roles]]


def test_security_role_skipped_for_fun() -> None:
    from speclearn.commands.plan import ROLE_MATRIX
    from speclearn.roles.security import SecurityRole

    fun_roles = ROLE_MATRIX["fun"]
    assert SecurityRole not in fun_roles


def test_parse_verdict_cleared_on_its_own_line() -> None:
    assert parse_verdict("Here is my review.\n\nCLEARED\n\nYour idea is solid.") == "cleared"


def test_parse_verdict_blocked_on_its_own_line() -> None:
    assert parse_verdict("BLOCKED\n\nYou cannot defend your assumption.") == "blocked"


def test_parse_verdict_challenged_on_its_own_line() -> None:
    assert parse_verdict("CHALLENGED\n\nYour differentiation is weak.") == "challenged"


def test_parse_verdict_does_not_match_word_embedded_in_text() -> None:
    # "blocked" and "challenged" appear in prose but NOT as standalone lines
    response = (
        "Your assumption could be challenged by competitors.\n"
        "The idea is not blocked by prior art.\n"
        "Cleared is a high bar."
    )
    assert parse_verdict(response) == "cleared"


def test_parse_verdict_defaults_to_cleared_when_no_verdict_line() -> None:
    response = "This project looks interesting. No verdict word on its own line."
    assert parse_verdict(response) == "cleared"


def test_parse_verdict_case_insensitive() -> None:
    assert parse_verdict("Blocked\nYou should rethink this.") == "blocked"
    assert parse_verdict("challenged\nWeak differentiation.") == "challenged"


def test_role_results_saved_to_json(tmp_path: Path) -> None:
    import json

    results_path = tmp_path / "role_results.json"
    results = [RoleResult(role_name="Researcher", verdict="cleared", summary="OK")]
    from speclearn.commands.plan import save_role_results

    save_role_results(results, results_path)
    data = json.loads(results_path.read_text())
    assert len(data) == 1
    assert data[0]["role_name"] == "Researcher"
