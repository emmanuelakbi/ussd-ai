"""Sending SMS through Africa's Talking, or into the simulator outbox (Requirement 4)."""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass, field

import httpx

from app.gsm import split_sms

log = logging.getLogger("ussd_ai.telco")

# Legacy endpoint: the only one that works with the sandbox today (docs/RESEARCH-LOG.md R7).
AT_LIVE_URL = "https://api.africastalking.com/version1/messaging"
AT_SANDBOX_URL = "https://api.sandbox.africastalking.com/version1/messaging"
AT_OK_CODES = {100, 101, 102}

# The browser phone uses numbers in this range. They never reach a real network.
SIM_PREFIX = "+234000"


def mask(phone: str) -> str:
    return f"***{phone[-4:]}" if len(phone) > 4 else "***"


def is_sim_number(phone: str) -> bool:
    return phone.startswith(SIM_PREFIX)


@dataclass
class Outbox:
    """SMS captured for the browser phone instead of being sent."""

    messages: list[dict] = field(default_factory=list)

    async def send(self, to: str, message: str) -> bool:
        self.messages.append({"to": to, "message": message, "parts": split_sms(message)})
        return True


@dataclass
class ATSender:
    username: str
    api_key: str
    sender_id: str | None = None
    transport: httpx.AsyncBaseTransport | None = None

    @classmethod
    def from_env(cls) -> "ATSender | None":
        username, api_key = os.getenv("AT_USERNAME"), os.getenv("AT_API_KEY")
        if not username or not api_key:
            return None
        return cls(username=username, api_key=api_key, sender_id=os.getenv("AT_SENDER_ID") or None)

    @property
    def url(self) -> str:
        return AT_SANDBOX_URL if self.username == "sandbox" else AT_LIVE_URL

    async def send(self, to: str, message: str) -> bool:
        form = {"username": self.username, "to": to, "message": message}
        if self.sender_id:
            form["from"] = self.sender_id
        try:
            async with httpx.AsyncClient(transport=self.transport, timeout=4.0) as client:
                resp = await client.post(
                    self.url,
                    headers={"apiKey": self.api_key, "Accept": "application/json"},
                    data=form,
                )
                resp.raise_for_status()
                recipients = resp.json()["SMSMessageData"]["Recipients"]
        except (httpx.HTTPError, KeyError, ValueError) as exc:
            log.warning("SMS to %s failed: %s", mask(to), type(exc).__name__)
            return False
        ok = bool(recipients) and all(r.get("statusCode") in AT_OK_CODES for r in recipients)
        if not ok:
            log.warning("SMS to %s rejected: %s", mask(to), [r.get("status") for r in recipients])
        return ok


async def no_sender(to: str, message: str) -> bool:
    log.warning("SMS to %s not sent: AT_USERNAME/AT_API_KEY not set", mask(to))
    return False
