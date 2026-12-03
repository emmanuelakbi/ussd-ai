"""Gemini client with a hard time limit, a small cache and a demo mode (Requirement 3, 5.5)."""

from __future__ import annotations

import asyncio
import logging
import os
import time
from collections import OrderedDict
from dataclasses import dataclass, field

import httpx

from app.prompts import Kind, system_prompt, user_prompt

log = logging.getLogger("ussd_ai.ai")

DEFAULT_MODEL = "gemini-3.5-flash-lite"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


class AIUnavailable(Exception):
    """The AI did not answer in time or returned an error."""


@dataclass(frozen=True)
class Answer:
    text: str
    source: str  # "gemini", "cache" or "demo"
    ms: int


@dataclass
class AIClient:
    api_key: str | None = None
    model: str = DEFAULT_MODEL
    timeout: float = 6.5
    transport: httpx.AsyncBaseTransport | None = None  # tests inject a fake
    cache_size: int = 512
    cache_ttl: float = 3600.0
    _cache: OrderedDict = field(default_factory=OrderedDict, repr=False)

    @classmethod
    def from_env(cls) -> "AIClient":
        return cls(
            api_key=os.getenv("GEMINI_API_KEY") or None,
            model=os.getenv("GEMINI_MODEL") or DEFAULT_MODEL,
            timeout=float(os.getenv("AI_TIMEOUT_SECONDS", "6.5")),
        )

    @property
    def mode(self) -> str:
        return "gemini" if self.api_key else "demo"

    async def answer(
        self,
        kind: Kind,
        topic: str | None,
        lang: str,
        lang_chosen: bool,
        questions: tuple[str, ...],
        country: str | None = None,
    ) -> Answer:
        start = time.perf_counter()
        questions = tuple(q[:200] for q in questions[-4:])
        key = (kind, topic, lang, lang_chosen, country, questions, self.model)
        hit = self._cache_get(key)
        if hit is not None:
            return Answer(hit, "cache", _ms(start))
        if not self.api_key:
            return Answer(_demo_answer(kind, questions[-1]), "demo", _ms(start))
        try:
            text = await asyncio.wait_for(
                self._call_gemini(system_prompt(kind, topic, lang, lang_chosen, country), user_prompt(questions), kind),
                timeout=self.timeout,
            )
        except (asyncio.TimeoutError, httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
            log.warning("AI unavailable: %s", type(exc).__name__)
            raise AIUnavailable(str(exc) or type(exc).__name__) from exc
        if not text.strip():
            raise AIUnavailable("empty answer")
        self._cache_put(key, text)
        return Answer(text, "gemini", _ms(start))

    async def _call_gemini(self, system: str, user: str, kind: Kind) -> str:
        body = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {"temperature": 0.4, "maxOutputTokens": 1024},
        }
        async with httpx.AsyncClient(transport=self.transport, timeout=self.timeout) as client:
            resp = await client.post(
                GEMINI_URL.format(model=self.model),
                headers={"x-goog-api-key": self.api_key or "", "Content-Type": "application/json"},
                json=body,
            )
            resp.raise_for_status()
            data = resp.json()
        parts = data["candidates"][0]["content"]["parts"]
        return " ".join(p.get("text", "") for p in parts if not p.get("thought")).strip()

    def _cache_get(self, key):
        item = self._cache.get(key)
        if item is None:
            return None
        text, stored = item
        if time.monotonic() - stored > self.cache_ttl:
            self._cache.pop(key, None)
            return None
        self._cache.move_to_end(key)
        return text

    def _cache_put(self, key, text: str) -> None:
        self._cache[key] = (text, time.monotonic())
        self._cache.move_to_end(key)
        while len(self._cache) > self.cache_size:
            self._cache.popitem(last=False)


def _ms(start: float) -> int:
    return int((time.perf_counter() - start) * 1000)


def _demo_answer(kind: Kind, question: str) -> str:
    if kind == "short":
        return f"(demo) AI key not set. You asked: {question}"
    return (
        f"(demo) This is where the full answer to '{question}' would be. "
        "Set GEMINI_API_KEY to get real answers."
    )
