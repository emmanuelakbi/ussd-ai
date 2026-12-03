"""FastAPI routes: Africa's Talking webhooks, the browser-phone API and the landing page."""

from __future__ import annotations

import logging
import time
import uuid
from collections import defaultdict, deque
from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app import gsm
from app.ai import AIClient, AIUnavailable
from app.menus import MENUS
from app.prompts import country_from_phone
from app.safety import is_emergency
from app.telco import ATSender, Outbox, SIM_PREFIX, is_sim_number, mask, no_sender
from app.ussd import render, resolve

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")
log = logging.getLogger("ussd_ai")

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
SERVICE_CODE = "*384*55#"

app = FastAPI(title="USSD-AI", version="0.1.0", docs_url="/api/docs", redoc_url=None)
app.state.ai = AIClient.from_env()
app.state.at = ATSender.from_env()
if STATIC_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# ---------- simulator rate limit (Requirement 7.5) ----------

class RateLimiter:
    def __init__(self, limit: int, window: float) -> None:
        self.limit, self.window = limit, window
        self.hits: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        q = self.hits[key]
        while q and now - q[0] > self.window:
            q.popleft()
        if len(q) >= self.limit:
            return False
        q.append(now)
        return True


app.state.limiter = RateLimiter(limit=60, window=600)


def client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")
    return forwarded.split(",")[0].strip() or (request.client.host if request.client else "unknown")


def sms_sender_for(phone: str):
    if is_sim_number(phone):
        return None  # caller supplies an outbox
    at: ATSender | None = app.state.at
    return at.send if at else no_sender


# ---------- Africa's Talking webhooks ----------

@app.post("/ussd", response_class=PlainTextResponse)
async def ussd_webhook(
    sessionId: str = Form(""),
    serviceCode: str = Form(""),
    phoneNumber: str = Form(""),
    networkCode: str = Form(""),
    text: str = Form(""),
) -> str:
    start = time.perf_counter()
    outbox = Outbox()
    sender = sms_sender_for(phoneNumber) or outbox.send
    reply = await render(resolve(text), app.state.ai, sender, phoneNumber)
    log.info(
        "ussd session=%s phone=%s depth=%d kind=%s source=%s ms=%d",
        sessionId[-6:], mask(phoneNumber), len(text.split("*")) if text else 0,
        reply.kind, reply.source, (time.perf_counter() - start) * 1000,
    )
    return reply.text


async def sms_answer(text: str, phone: str = "") -> tuple[str, str]:
    """Answer an incoming SMS. Returns (message, source)."""
    question = text.strip()
    if not question or question.upper() in {"HELP", "MENU", "START"}:
        return (
            f"USSD-AI: text any question to this number, or dial {SERVICE_CODE} for the menu. "
            "Works on any phone, no data needed.",
            "static",
        )
    if is_emergency(question):
        return MENUS["en"].emergency, "safety"
    try:
        country = None if is_sim_number(phone) else country_from_phone(phone)
        answer = await app.state.ai.answer("long", None, "en", False, (question,), country)
    except AIUnavailable:
        return "Sorry, the network is slow. Please send your question again in a minute.", "error"
    return gsm.clean_ai_text(answer.text, gsm.SMS_MAX), answer.source


@app.post("/sms", response_class=PlainTextResponse)
async def sms_webhook(
    from_: str = Form("", alias="from"),
    to: str = Form(""),
    text: str = Form(""),
) -> str:
    message, source = await sms_answer(text, from_)
    sender = sms_sender_for(from_) or no_sender
    sent = await sender(from_, message)
    log.info("sms from=%s source=%s sent=%s", mask(from_), source, sent)
    return "OK"


# ---------- browser phone API ----------

class SimUssd(BaseModel):
    sessionId: str = Field(default_factory=lambda: f"sim-{uuid.uuid4().hex[:12]}", max_length=64)
    phoneNumber: str = Field(default=f"{SIM_PREFIX}1234567", max_length=20)
    serviceCode: str = Field(default=SERVICE_CODE, max_length=20)
    text: str = Field(default="", max_length=1200)


class SimSms(BaseModel):
    phoneNumber: str = Field(default=f"{SIM_PREFIX}1234567", max_length=20)
    text: str = Field(max_length=480)


def _too_many() -> JSONResponse:
    return JSONResponse(
        {"error": "Too many tries from this network. Please wait a few minutes and dial again."},
        status_code=429,
    )


def _sim_phone(phone: str) -> str:
    # The browser phone can only ever use simulator numbers, so it can never send a real SMS.
    return phone if is_sim_number(phone) else f"{SIM_PREFIX}1234567"


AI_SCREENS = {"ANSWER", "SMS_SENT"}


@app.post("/api/sim/ussd")
async def sim_ussd(body: SimUssd, request: Request):
    state = resolve(body.text)
    # Only screens that call the AI count towards the limit; menus are free to explore.
    if state.screen in AI_SCREENS and not app.state.limiter.allow(client_ip(request)):
        return _too_many()
    phone = _sim_phone(body.phoneNumber)
    start = time.perf_counter()
    outbox = Outbox()
    reply = await render(state, app.state.ai, outbox.send, phone)
    ms = int((time.perf_counter() - start) * 1000)
    return {
        "reply": reply.text,
        "kind": reply.kind,
        "body": reply.body,
        "chars": gsm.gsm_length(reply.body),
        "limit": gsm.USSD_MAX,
        "ms": ms,
        "source": reply.source,
        "screen": state.screen,
        "lang": state.lang,
        "topic": state.topic,
        "questions": len(state.questions),
        "request": {
            "sessionId": body.sessionId,
            "serviceCode": body.serviceCode,
            "phoneNumber": phone,
            "networkCode": "62130",
            "text": body.text,
        },
        "sms": outbox.messages,
    }


@app.post("/api/sim/sms")
async def sim_sms(body: SimSms, request: Request):
    if not app.state.limiter.allow(client_ip(request)):
        return _too_many()
    start = time.perf_counter()
    message, source = await sms_answer(body.text)
    return {
        "message": message,
        "parts": gsm.split_sms(message),
        "chars": gsm.gsm_length(message),
        "ms": int((time.perf_counter() - start) * 1000),
        "source": source,
    }


@app.get("/health")
async def health():
    ai: AIClient = app.state.ai
    return {"ok": True, "ai": ai.mode, "model": ai.model, "sms": "africastalking" if app.state.at else "off"}


@app.get("/", include_in_schema=False)
async def home():
    index = STATIC_DIR / "index.html"
    if index.exists():
        return FileResponse(index)
    return PlainTextResponse(f"USSD-AI is running. Dial {SERVICE_CODE}.")
