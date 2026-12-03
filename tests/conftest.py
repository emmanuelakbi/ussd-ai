from __future__ import annotations

import pytest
from hypothesis import settings

from app.ai import AIUnavailable, Answer

# Full runs use "thorough". The save hook passes --hypothesis-profile=fast to stay quick.
settings.register_profile("thorough", max_examples=300, deadline=None)
settings.register_profile("fast", max_examples=40, deadline=None)
settings.load_profile("thorough")


class FakeAI:
    """Returns a fixed answer, or raises AIUnavailable when `fail` is set. Records calls."""

    def __init__(self, text: str = "Osmosis is water moving through a membrane.", fail: bool = False):
        self.text, self.fail = text, fail
        self.calls: list[tuple] = []
        self.mode, self.model = "fake", "fake-model"
        self.countries: list = []

    async def answer(self, kind, topic, lang, lang_chosen, questions, country=None):
        self.calls.append((kind, topic, lang, lang_chosen, questions))
        self.countries.append(country)
        if self.fail:
            raise AIUnavailable("down")
        return Answer(self.text, "gemini", 5)


class Sent:
    def __init__(self, ok: bool = True):
        self.ok = ok
        self.messages: list[tuple[str, str]] = []

    async def __call__(self, to: str, message: str) -> bool:
        self.messages.append((to, message))
        return self.ok


@pytest.fixture
def fake_ai():
    return FakeAI()


@pytest.fixture
def sent():
    return Sent()
