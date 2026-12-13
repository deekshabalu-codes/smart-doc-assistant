"""Tests for the AI client.

The real Claude API is replaced with a small fake ("mock"), so these tests
are free, fast, and need no API key or internet connection.
"""

from types import SimpleNamespace

import anthropic
import httpx2
import pytest

from src.llm_client import FALLBACK_BETA, friendly_error, stream_answer


class FakeStream:
    """Behaves like the SDK's stream object, with a pre-written answer."""

    def __init__(self, chunks, stop_reason):
        self.text_stream = iter(chunks)
        self._stop_reason = stop_reason

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def get_final_message(self):
        return SimpleNamespace(stop_reason=self._stop_reason)


class FakeClient:
    """Records what we sent and returns a FakeStream."""

    def __init__(self, chunks=("Hello", " world"), stop_reason="end_turn"):
        self.sent = None
        self._stream = FakeStream(chunks, stop_reason)
        self.beta = SimpleNamespace(messages=SimpleNamespace(stream=self._record))

    def _record(self, **kwargs):
        self.sent = kwargs
        return self._stream


def test_streams_answer_text():
    client = FakeClient()
    answer = "".join(stream_answer(client, "claude-opus-5-5", "summary", "Some text"))
    assert answer == "Hello world"


def test_sends_document_model_and_fallbacks():
    client = FakeClient()
    list(stream_answer(client, "claude-opus-5-5", "qa", "Some text", "Why?"))
    sent = client.sent
    assert sent["model"] == "claude-opus-5-5"
    assert "<document>\nSome text\n</document>" in sent["messages"][0]["content"]
    assert sent["betas"] == [FALLBACK_BETA]
    assert sent["fallbacks"] == "default"


def test_no_fallbacks_for_models_without_them():
    client = FakeClient()
    list(stream_answer(client, "claude-haiku-5-5", "summary", "Some text"))
    assert "fallbacks" not in client.sent


def test_refusal_adds_a_note():
    client = FakeClient(chunks=[], stop_reason="refusal")
    answer = "".join(stream_answer(client, "claude-opus-5-5", "summary", "Text"))
    assert "declined" in answer


def test_long_answer_cut_off_adds_a_note():
    client = FakeClient(chunks=["Partial"], stop_reason="max_tokens")
    answer = "".join(stream_answer(client, "claude-opus-5-5", "summary", "Text"))
    assert answer.startswith("Partial") and "cut short" in answer


def _api_error(error_class, status):
    request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
    response = httpx2.Response(status, request=request)
    return error_class("error", response=response, body=None)


@pytest.mark.parametrize(
    "error, expected",
    [
        (_api_error(anthropic.AuthenticationError, 401), "API key wasn't accepted"),
        (_api_error(anthropic.RateLimitError, 429), "Too many requests"),
        (_api_error(anthropic.InternalServerError, 500), "returned an error (500)"),
        (
            anthropic.APIConnectionError(
                request=httpx2.Request("POST", "https://api.anthropic.com")
            ),
            "internet connection",
        ),
        (TypeError("Could not resolve authentication method."), "No API key found"),
    ],
)
def test_friendly_error_messages(error, expected):
    assert expected in friendly_error(error)
