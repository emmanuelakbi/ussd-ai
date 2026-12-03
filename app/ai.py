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
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_GROQ_MODEL = "openai/gpt-oss-20b"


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
    groq_key: str | None = None
    groq_model: str = DEFAULT_GROQ_MODEL
    # Gemini goes first. If it has not answered after this many seconds, Groq is asked too
    # and the first good answer wins. This keeps Groq's small free allowance for slow moments.
    hedge_after: float = 2.5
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
            groq_key=os.getenv("GROQ_API_KEY") or None,
            groq_model=os.getenv("GROQ_MODEL") or DEFAULT_GROQ_MODEL,
            hedge_after=float(os.getenv("AI_HEDGE_SECONDS", "2.5")),
        )

    @property
    def mode(self) -> str:
        if self.api_key and self.groq_key:
            return "gemini+groq"
        if self.api_key:
            return "gemini"
        return "groq" if self.groq_key else "demo"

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
        if not self.api_key and not self.groq_key:
            return Answer(_demo_answer(kind, questions[-1]), "demo", _ms(start))
        system, user = system_prompt(kind, topic, lang, lang_chosen, country), user_prompt(questions)
        try:
            text, source = await asyncio.wait_for(self._generate(system, user, kind), timeout=self.timeout)
        except (asyncio.TimeoutError, httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
            log.warning("AI unavailable: %s", type(exc).__name__)
            raise AIUnavailable(str(exc) or type(exc).__name__) from exc
        self._cache_put(key, text)
        return Answer(text, source, _ms(start))

    async def _generate(self, system: str, user: str, kind: Kind) -> tuple[str, str]:
        """Ask Gemini; if it is slow or fails, ask Groq as well. First non-empty answer wins."""
        providers = []
        if self.api_key:
            providers.append(("gemini", lambda: self._call_gemini(system, user, kind)))
        if self.groq_key:
            providers.append(("groq", lambda: self._call_groq(system, user, kind)))
        tasks: dict[asyncio.Task, str] = {}
        errors: list[BaseException] = []
        try:
            name, make = providers[0]
            tasks[asyncio.create_task(make())] = name
            backups = providers[1:]
            while tasks:
                wait_for = self.hedge_after if backups else None
                done, _ = await asyncio.wait(tasks, timeout=wait_for, return_when=asyncio.FIRST_COMPLETED)
                for task in done:
                    source = tasks.pop(task)
                    exc = task.exception()
                    if exc is None and task.result().strip():
                        return task.result(), source
                    errors.append(exc or ValueError(f"empty answer from {source}"))
                if backups and (not done or not tasks):
                    name, make = backups.pop(0)
                    tasks[asyncio.create_task(make())] = name
            raise errors[-1] if errors else ValueError("no answer")
        finally:
            for task in tasks:
                task.cancel()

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

    async def _call_groq(self, system: str, user: str, kind: Kind) -> str:
        body = {
            "model": self.groq_model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0.4,
            "max_tokens": 600,
        }
        if self.groq_model.startswith("openai/gpt-oss"):
            body["reasoning_effort"] = "low"
        async with httpx.AsyncClient(transport=self.transport, timeout=self.timeout) as client:
            resp = await client.post(
                GROQ_URL, headers={"Authorization": f"Bearer {self.groq_key}"}, json=body
            )
            resp.raise_for_status()
            data = resp.json()
        return (data["choices"][0]["message"].get("content") or "").strip()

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
