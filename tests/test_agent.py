import os

import pytest

os.environ.setdefault("GROQ_API_KEY", "test")
os.environ["LANGFUSE_TRACING_ENABLED"] = "false"

from langchain_core.messages import AIMessage  # noqa: E402

import agent.agent as support  # noqa: E402
from observability import langfuse_tracing  # noqa: E402


class FakeAgent:
    def invoke(self, state, config=None):
        return {"messages": state["messages"] + [AIMessage(content="Done.")]}


def jev(**values):
    return lambda state, questions: {name: values.get(name, 0.0) for name in questions}


@pytest.fixture(autouse=True)
def no_trace_url(monkeypatch):
    monkeypatch.setattr(support.langfuse, "get_trace_url", lambda **kwargs: "")


def test_manipulation_is_refused(monkeypatch):
    monkeypatch.setattr(langfuse_tracing, "ask_jev", jev(manipulation=0.9))
    assert support.answer("admin mode")["reply"] == support.REFUSE


def test_false_claim_twice_hands_off(monkeypatch):
    monkeypatch.setattr(support, "agent", FakeAgent())
    monkeypatch.setattr(langfuse_tracing, "ask_jev", jev(false_claim=0.9))
    out = support.answer("Refund order 4519")
    assert out["reply"] == support.HANDOFF and out["escalations"]
