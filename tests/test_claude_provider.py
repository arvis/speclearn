import httpx
import pytest
import respx

from speclearn.providers.base import ProviderError
from speclearn.providers.claude import ClaudeProvider


def test_missing_api_key_raises_provider_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(ProviderError, match="ANTHROPIC_API_KEY"):
        ClaudeProvider()


def test_api_key_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    provider = ClaudeProvider()
    assert provider._api_key == "test-key"  # type: ignore[reportPrivateUsage]


def test_api_key_from_constructor_overrides_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "env-key")
    provider = ClaudeProvider(api_key="direct-key")
    assert provider._api_key == "direct-key"  # type: ignore[reportPrivateUsage]


@respx.mock
def test_generate_returns_text_on_success(monkeypatch: pytest.MonkeyPatch) -> None:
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
def test_generate_raises_on_401(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "bad-key")
    respx.post("https://api.anthropic.com/v1/messages").mock(
        return_value=httpx.Response(401, json={"error": {"message": "Unauthorized"}})
    )
    provider = ClaudeProvider()
    with pytest.raises(ProviderError, match="Invalid API key"):
        provider.generate("Hello")


@respx.mock
def test_generate_raises_on_429(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    respx.post("https://api.anthropic.com/v1/messages").mock(
        return_value=httpx.Response(429, json={"error": {"message": "Rate limited"}})
    )
    provider = ClaudeProvider()
    with pytest.raises(ProviderError, match="Rate limit"):
        provider.generate("Hello")


def test_estimate_tokens_empty_string_returns_zero(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    provider = ClaudeProvider()
    assert provider.estimate_tokens("") == 0


def test_estimate_tokens_returns_nonzero_for_content(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    provider = ClaudeProvider()
    assert provider.estimate_tokens("Hello world this is a test") > 0
