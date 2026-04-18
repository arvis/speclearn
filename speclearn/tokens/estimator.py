from dataclasses import dataclass

from speclearn.providers.base import BaseProvider

_SPEC_MULTIPLIER = 10
_LEARN_MULTIPLIER = 5
_USD_PER_TOKEN = (3 + 15) / 2 / 1_000_000


@dataclass
class CostEstimate:
    spec_tokens: int
    learn_tokens: int
    total_tokens: int
    approx_usd: float


def estimate_generation_cost(
    idea_text: str,
    stack: str,  # noqa: ARG001
    learn_mode: bool,
    provider: BaseProvider,
) -> CostEstimate:
    base = provider.estimate_tokens(idea_text)
    spec_tokens = base * _SPEC_MULTIPLIER
    learn_tokens = base * _LEARN_MULTIPLIER if learn_mode else 0
    total_tokens = spec_tokens + learn_tokens
    approx_usd = total_tokens * _USD_PER_TOKEN
    return CostEstimate(
        spec_tokens=spec_tokens,
        learn_tokens=learn_tokens,
        total_tokens=total_tokens,
        approx_usd=approx_usd,
    )


def format_cost_summary(estimate: CostEstimate) -> str:
    return (
        f"Estimated tokens : {estimate.total_tokens:,}\n"
        f"  Spec           : {estimate.spec_tokens:,}\n"
        f"  Learn          : {estimate.learn_tokens:,}\n"
        f"Approx cost (USD): ${estimate.approx_usd:.4f}"
    )
