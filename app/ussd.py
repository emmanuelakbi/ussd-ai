"""USSD menu state machine (design.md, "State machine").

`resolve` is pure: it replays the chain Africa's Talking sends and returns where the user is.
`render` does the I/O for the current screen only, so each request makes at most one AI call.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass, replace
from typing import Literal, Protocol

from app import gsm
from app.ai import AIUnavailable, Answer
from app.menus import LANG_KEYS, LANGUAGE_MENU, MENUS, TOPIC_KEYS
from app.prompts import Kind, country_from_phone
from app.telco import is_sim_number
from app.safety import is_emergency

Screen = Literal["MAIN", "LANG", "ASK", "ANSWER", "SMS_SENT", "EXIT"]
Note = Literal["", "invalid", "empty"]

ANSWER_MAX = 120
MAX_QUESTIONS = 6

SmsSender = Callable[[str, str], Awaitable[bool]]


class AnswerSource(Protocol):
    async def answer(
        self,
        kind: Kind,
        topic: str | None,
        lang: str,
        lang_chosen: bool,
        questions: tuple[str, ...],
        country: str | None = None,
    ) -> Answer: ...


@dataclass(frozen=True)
class State:
    screen: Screen = "MAIN"
    lang: str = "en"
    lang_chosen: bool = False
    topic: str | None = None
    questions: tuple[str, ...] = ()
    note: Note = ""


@dataclass(frozen=True)
class Reply:
    kind: Literal["CON", "END"]
    body: str
    source: str = "static"  # static, gemini, cache, demo, safety, error

    @property
    def text(self) -> str:
        return f"{self.kind} {self.body}"


def resolve(chain: str) -> State:
    state = State()
    if not chain:
        return state
    for token in chain.split("*"):
        state = step(state, token.strip())
    return state


def step(s: State, token: str) -> State:
    s = replace(s, note="")
    if s.screen in ("SMS_SENT", "EXIT"):
        return s
    if token == "00":
        return State(lang=s.lang, lang_chosen=s.lang_chosen)

    if s.screen == "MAIN":
        if token in TOPIC_KEYS:
            return replace(s, screen="ASK", topic=token, questions=())
        if token == "5":
            return replace(s, screen="LANG")
        return replace(s, note="invalid")

    if s.screen == "LANG":
        if token in LANG_KEYS:
            return replace(s, screen="MAIN", lang=LANG_KEYS[token], lang_chosen=True)
        if token == "0":
            return replace(s, screen="MAIN")
        return replace(s, note="invalid")

    if s.screen == "ASK":
        if not token:
            return replace(s, note="empty")
        questions = (s.questions + (token[:200],))[-MAX_QUESTIONS:]
        return replace(s, screen="ANSWER", questions=questions)

    # ANSWER
    if token == "1":
        return replace(s, screen="SMS_SENT")
    if token == "2":
        return replace(s, screen="ASK")
    if token == "0":
        return replace(s, screen="EXIT")
    if token == "3":  # try again after a slow network
        return s
    return replace(s, note="invalid")


def _with_note(note_text: str, body: str) -> str:
    return f"{note_text}\n{body}" if note_text else body


async def render(state: State, ai: AnswerSource, send_sms: SmsSender, phone: str) -> Reply:
    reply = await _render(state, ai, send_sms, phone)
    # Last guard for Requirement 5: GSM-7 only and within the USSD screen limit.
    return replace(reply, body=gsm.fit(gsm.to_gsm7(reply.body), gsm.USSD_MAX))


async def _render(state: State, ai: AnswerSource, send_sms: SmsSender, phone: str) -> Reply:
    m = MENUS.get(state.lang, MENUS["en"])
    note = {"invalid": m.invalid, "empty": m.empty}.get(state.note, "")

    if state.screen == "MAIN":
        return Reply("CON", _with_note(note, m.main))

    if state.screen == "LANG":
        return Reply("CON", _with_note(note, LANGUAGE_MENU))

    if state.screen == "ASK":
        topic_name = m.topics.get(state.topic or "1", "")
        prompt = m.follow_up if state.questions else m.ask.format(topic=topic_name)
        return Reply("CON", _with_note(note, f"{prompt}\n{m.home}"))

    if state.screen == "EXIT":
        return Reply("END", m.exit)

    question = state.questions[-1] if state.questions else ""
    # Test numbers from the browser phone carry no real country.
    country = None if is_sim_number(phone) else country_from_phone(phone)
    if is_emergency(question):
        return Reply("END", m.emergency, "safety")

    if state.screen == "ANSWER":
        try:
            answer = await ai.answer("short", state.topic, state.lang, state.lang_chosen, state.questions, country)
        except AIUnavailable:
            return Reply("CON", m.slow, "error")
        head = _with_note(note, "")
        budget = min(ANSWER_MAX, gsm.USSD_MAX - gsm.gsm_length(head) - gsm.gsm_length(m.options) - 1)
        text = gsm.clean_ai_text(answer.text, budget)
        return Reply("CON", f"{head}{text}\n{m.options}", answer.source)

    # SMS_SENT
    try:
        answer = await ai.answer("long", state.topic, state.lang, state.lang_chosen, state.questions, country)
    except AIUnavailable:
        return Reply("END", m.sms_failed, "error")
    message = gsm.clean_ai_text(answer.text, gsm.SMS_MAX)
    sent = await send_sms(phone, message)
    return Reply("END", m.sms_sent if sent else m.sms_failed, answer.source)
