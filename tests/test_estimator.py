from unittest.mock import MagicMock

from speclearn.tokens.estimator import CostEstimate, estimate_generation_cost, format_cost_summary


def make_mock_provider(tokens_per_call: int = 100) -> MagicMock:
    provider = MagicMock()
    provider.estimate_tokens.return_value = tokens_per_call
    return provider


def test_estimate_returns_cost_estimate() -> None:
    provider = make_mock_provider(500)
    result = estimate_generation_cost("My idea text", "fastapi", False, provider)
    assert isinstance(result, CostEstimate)
    assert result.total_tokens > 0
    assert result.approx_usd >= 0


def test_learn_mode_increases_token_estimate() -> None:
    provider = make_mock_provider(500)
    without_learn = estimate_generation_cost("idea", "fastapi", False, provider)
    with_learn = estimate_generation_cost("idea", "fastapi", True, provider)
    assert with_learn.total_tokens > without_learn.total_tokens


def test_learn_tokens_zero_without_learn_mode() -> None:
    provider = make_mock_provider(500)
    result = estimate_generation_cost("idea", "fastapi", False, provider)
    assert result.learn_tokens == 0


def test_format_cost_summary_returns_string() -> None:
    estimate = CostEstimate(spec_tokens=2000, learn_tokens=0, total_tokens=2000, approx_usd=0.036)
    result = format_cost_summary(estimate)
    assert isinstance(result, str)
    assert len(result) > 0
