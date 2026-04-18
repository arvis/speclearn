# Phase 06 — Claude API Provider
**Task 1.6 | Tests first. Use httpx mocks — no real API calls in tests.**

---

## Goal

A typed provider abstraction and a working Claude API client. Token
estimator shows cost before generation. No test ever hits the real API.

---

## Files to create

### `speclearn/providers/base.py`

```python
from abc import ABC, abstractmethod


class ProviderError(Exception):
    pass


class BaseProvider(ABC):

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system: str = "",
        max_tokens: int = 4096,
    ) -> str: ...

    @abstractmethod
    def estimate_tokens(self, text: str) -> int: ...
```

### `speclearn/providers/claude.py`

```python
import os
import httpx
from speclearn.providers.base import BaseProvider, ProviderError

CLAUDE_MODEL = "claude-sonnet-4-6"
CLAUDE_API_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_VERSION = "2023-06-01"


class ClaudeProvider(BaseProvider):

    def __init__(self, api_key: str | None = None) -> None:
        self._api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self._api_key:
            raise ProviderError(
                "ANTHROPIC_API_KEY not set. "
                "Run: export ANTHROPIC_API_KEY=your-key-here"
            )

    def generate(
        self,
        prompt: str,
        system: str = "",
        max_tokens: int = 4096,
    ) -> str: ...

    def estimate_tokens(self, text: str) -> int:
        # Character-based approximation: ~4 chars per token
        return max(0, len(text) // 4)
```

**`generate` behaviour:**
- POST to `CLAUDE_API_URL` with `anthropic-version` header
- On HTTP 401 → raise `ProviderError("Invalid API key. Check ANTHROPIC_API_KEY.")`
- On HTTP 429 → raise `ProviderError("Rate limit reached. Wait a moment and retry.")`
- On HTTP timeout → raise `ProviderError("Request timed out. Check your network connection.")`
- On any other non-2xx → raise `ProviderError(f"API error {status_code}: {message}")`
- Returns `response["content"][0]["text"]`

### `speclearn/tokens/estimator.py`

```python
from dataclasses import dataclass
from speclearn.providers.base import BaseProvider


@dataclass
class CostEstimate:
    spec_tokens: int
    learn_tokens: int
    total_tokens: int
    approx_usd: float


def estimate_generation_cost(
    idea_text: str,
    stack: str,
    learn_mode: bool,
    provider: BaseProvider,
) -> CostEstimate: ...


def format_cost_summary(estimate: CostEstimate) -> str:
    """Returns a rich-formatted table string for terminal display."""
    ...
```

**Token pricing reference** (claude-sonnet-4-6, approximation for display only):
- Input: ~$3 / 1M tokens
- Output: ~$15 / 1M tokens
- Use a 50/50 input/output split for the estimate
- Total formula: `total_tokens * (3 + 15) / 2 / 1_000_000`

---

## Tests to write

### `tests/test_claude_provider.py`

```python
import pytest
import httpx
import respx  # or use httpx.MockTransport
from speclearn.providers.claude import ClaudeProvider
from speclearn.providers.base import ProviderError


def test_missing_api_key_raises_provider_error(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(ProviderError, match="ANTHROPIC_API_KEY"):
        ClaudeProvider()


def test_api_key_from_environment(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    provider = ClaudeProvider()
    assert provider._api_key == "test-key"


def test_api_key_from_constructor_overrides_env(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "env-key")
    provider = ClaudeProvider(api_key="direct-key")
    assert provider._api_key == "direct-key"


@respx.mock
def test_generate_returns_text_on_success(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    respx.post("https://api.anthropic.com/v1/messages").mock(
        return_value=httpx.Response(
            200,
            json={"content": [{"type": "text", "text": "Hello world"}]},
        )
    )
    provider = ClaudeProvider()
    result = provider.generate("Say hello")
    assert result == "Hello world"


@respx.mock
def test_generate_raises_on_401(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "bad-key")
    respx.post("https://api.anthropic.com/v1/messages").mock(
        return_value=httpx.Response(401, json={"error": {"message": "Unauthorized"}})
    )
    provider = ClaudeProvider()
    with pytest.raises(ProviderError, match="Invalid API key"):
        provider.generate("Hello")


@respx.mock
def test_generate_raises_on_429(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    respx.post("https://api.anthropic.com/v1/messages").mock(
        return_value=httpx.Response(429, json={"error": {"message": "Rate limited"}})
    )
    provider = ClaudeProvider()
    with pytest.raises(ProviderError, match="Rate limit"):
        provider.generate("Hello")


def test_estimate_tokens_empty_string_returns_zero(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    provider = ClaudeProvider()
    assert provider.estimate_tokens("") == 0


def test_estimate_tokens_returns_nonzero_for_content(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    provider = ClaudeProvider()
    assert provider.estimate_tokens("Hello world this is a test") > 0
```

### `tests/test_estimator.py`

```python
import pytest
from unittest.mock import MagicMock
from speclearn.tokens.estimator import estimate_generation_cost, format_cost_summary, CostEstimate


def make_mock_provider(tokens_per_call: int = 100) -> MagicMock:
    provider = MagicMock()
    provider.estimate_tokens.return_value = tokens_per_call
    return provider


def test_estimate_returns_cost_estimate(tmp_path):
    provider = make_mock_provider(500)
    result = estimate_generation_cost("My idea text", "fastapi", False, provider)
    assert isinstance(result, CostEstimate)
    assert result.total_tokens > 0
    assert result.approx_usd >= 0


def test_learn_mode_increases_token_estimate():
    provider = make_mock_provider(500)
    without_learn = estimate_generation_cost("idea", "fastapi", False, provider)
    with_learn = estimate_generation_cost("idea", "fastapi", True, provider)
    assert with_learn.total_tokens > without_learn.total_tokens


def test_learn_tokens_zero_without_learn_mode():
    provider = make_mock_provider(500)
    result = estimate_generation_cost("idea", "fastapi", False, provider)
    assert result.learn_tokens == 0


def test_format_cost_summary_returns_string():
    estimate = CostEstimate(spec_tokens=2000, learn_tokens=0, total_tokens=2000, approx_usd=0.036)
    result = format_cost_summary(estimate)
    assert isinstance(result, str)
    assert len(result) > 0
```

---

## Suggested opening prompt

```
Read tests/test_claude_provider.py and tests/test_estimator.py.

Add respx to dev dependencies: uv add --dev respx

Implement:
1. speclearn/providers/base.py — BaseProvider ABC and ProviderError
2. speclearn/providers/claude.py — ClaudeProvider using httpx
3. speclearn/tokens/estimator.py — CostEstimate dataclass and
   estimate_generation_cost()

ClaudeProvider.generate() must map HTTP status codes to ProviderError
with human-readable messages. Never let an httpx exception propagate raw.

estimate_tokens("") must return 0, not raise.

Run failing tests first.
```

---

## Done criteria

- [ ] All provider and estimator tests pass
- [ ] No test makes a real HTTP call
- [ ] Missing API key raises `ProviderError` with setup instructions
- [ ] 401, 429, timeout all raise `ProviderError` with distinct messages
- [ ] `estimate_tokens("")` returns 0
- [ ] `learn_mode=True` produces higher token estimate than `False`
- [ ] `format_cost_summary` returns a non-empty string
- [ ] Ruff and pyright pass

---

## OWASP

- **A02 Cryptographic Failures**: API key is read from environment only — never from a config file, never logged, never included in error messages beyond "check ANTHROPIC_API_KEY".
- **A09 Security Logging Failures**: Do not log prompt content or API responses. Token counts only.

---

## Commit

```
feat(provider): Claude API provider with token estimator
```
