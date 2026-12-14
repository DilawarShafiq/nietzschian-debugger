"""Tests for the `/model <spec>` command inside the debug REPL."""

from __future__ import annotations

import asyncio

import pytest

from nietzschian_debugger.core import session_loop
from nietzschian_debugger.core.session import create_session
from nietzschian_debugger.llm import client, providers


@pytest.fixture(autouse=True)
def _on_claude(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    providers.configure(None)
    yield
    providers.configure(None)


def _run(monkeypatch, *lines):
    """Run a session fed with `lines`; return it and the history of each question."""
    histories = []

    def fake_question(system_prompt, messages, model, *args):
        histories.append(list(messages))
        return f"question {len(histories)}?", None

    async def no_summary(system_prompt, transcript, summary):
        return transcript, summary

    feed = iter(lines)
    monkeypatch.setattr(session_loop, "_generate_valid_question", fake_question)
    monkeypatch.setattr(session_loop, "check_and_summarize", no_summary)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(feed))
    session = create_session("some bug with no file paths", "nietzsche")
    asyncio.run(session_loop.run_session_loop(session))
    return session, histories


def test_switch_applies_to_following_turns_and_keeps_history(monkeypatch) -> None:
    pytest.importorskip("openai")
    session, histories = _run(
        monkeypatch, "first", "/model ollama:Qwen2.5-Coder", "second", "third", "exit"
    )
    # The command itself is not a turn and never reaches the model.
    assert [t.response for t in session.transcript] == ["first", "second", "third", "[exited]"]
    assert all("/model" not in m["content"] for h in histories for m in h)
    assert "first" in [m["content"] for m in histories[-1]]
    # Each turn records the model that wrote its question.
    assert [t.model for t in session.transcript] == [
        client.HAIKU_MODEL,
        client.HAIKU_MODEL,
        "Qwen2.5-Coder",
        "Qwen2.5-Coder",
    ]


def test_lifeline_after_switch_records_the_new_model(monkeypatch) -> None:
    pytest.importorskip("openai")
    session, _ = _run(monkeypatch, "/model ollama", "i give up", "exit")
    assert [t.model for t in session.transcript] == [client.HAIKU_MODEL, "llama3"]


@pytest.mark.parametrize("spec", ["olama:llama3", "nonsense", "openai", "custom"])
def test_bad_spec_reports_and_keeps_current_model(monkeypatch, spec) -> None:
    pytest.importorskip("openai")
    providers.configure("ollama:llama3")
    errors = []
    monkeypatch.setattr(session_loop, "display_error", errors.append)
    session, _ = _run(monkeypatch, f"/model {spec}", "exit")
    assert (providers.active(), providers.model_name()) == ("ollama", "llama3")
    assert len(errors) == 1 and "Still using ollama:llama3" in errors[0]
    assert [t.response for t in session.transcript] == ["[exited]"]


def test_back_to_claude(monkeypatch) -> None:
    providers.configure("ollama:llama3")
    monkeypatch.setattr(session_loop, "get_client", lambda: object())
    _run(monkeypatch, "/model claude", "exit")
    assert providers.active() is None


def test_claude_without_key_keeps_current_model(monkeypatch) -> None:
    providers.configure("ollama:llama3")

    def no_key():
        raise client.MissingApiKeyError()

    monkeypatch.setattr(session_loop, "get_client", no_key)
    _run(monkeypatch, "/MODEL claude", "exit")
    assert providers.active() == "ollama"


def test_bare_command_shows_current_model(monkeypatch) -> None:
    shown = []
    monkeypatch.setattr(session_loop, "display_dim", shown.append)
    _run(monkeypatch, "/model", "exit")
    assert any("Current model: claude" in line for line in shown)


def test_text_that_merely_starts_like_the_command_is_an_answer(monkeypatch) -> None:
    session, _ = _run(monkeypatch, "/models/user.py raises KeyError", "exit")
    assert session.transcript[0].response == "/models/user.py raises KeyError"
