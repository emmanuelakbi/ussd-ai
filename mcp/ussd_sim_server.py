"""MCP server that lets Kiro use USSD-AI like a feature phone (Requirement 8.2).

Tools:
  dial          Run a whole USSD session from a list of key presses and return every screen.
  send_sms      Text a question to the SMS door and return the SMS parts.
  audit_screens Check every fixed screen in all five languages against the phone limits.
  audit_flows   Dial a set of standard journeys in every language and flag any broken screen.

Run (Kiro starts it from .kiro/settings/mcp.json):
  uv run --offline python mcp/ussd_sim_server.py
Target: USSD_AI_URL (default http://127.0.0.1:8055). Point it at the live site to test production.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import httpx  # noqa: E402
from mcp.server.mcpserver import MCPServer  # noqa: E402

from app import gsm  # noqa: E402
from scripts.check_screens import audit  # noqa: E402

logging.getLogger("httpx").setLevel(logging.WARNING)

BASE_URL = os.getenv("USSD_AI_URL", "http://127.0.0.1:8055").rstrip("/")
SIM_PHONE = "+2340009990001"

mcp = MCPServer("ussd-sim", instructions="Dial USSD-AI like a button phone and audit its screens.")


def _check(body: str) -> list[str]:
    issues = []
    if gsm.gsm_length(body) > gsm.USSD_MAX:
        issues.append(f"too long: {gsm.gsm_length(body)}/{gsm.USSD_MAX}")
    if not gsm.is_gsm7(body):
        issues.append("non-GSM characters")
    if "*" in body.replace("*384*55#", "") or "#" in body.replace("*384*55#", ""):
        issues.append("Markdown symbols")
    return issues


async def _dial(inputs: list[str], base_url: str) -> list[dict]:
    screens = []
    chain: list[str] = []
    async with httpx.AsyncClient(timeout=15) as client:
        for i in range(len(inputs) + 1):
            text = "*".join(chain)
            r = await client.post(f"{base_url}/api/sim/ussd", json={"text": text, "phoneNumber": SIM_PHONE})
            r.raise_for_status()
            data = r.json()
            screens.append(
                {
                    "pressed": inputs[i - 1] if i else "(dial *384*55#)",
                    "reply": data["reply"],
                    "chars": data["chars"],
                    "ms": data["ms"],
                    "source": data["source"],
                    "sms": [m["message"] for m in data.get("sms", [])],
                    "issues": _check(data["body"]),
                }
            )
            if data["kind"] == "END" or i == len(inputs):
                break
            chain.append(inputs[i])
    return screens


@mcp.tool()
async def dial(inputs: list[str], base_url: str = BASE_URL) -> list[dict]:
    """Dial *384*55# and press each input in turn, like a person on a button phone.

    Example: ["5", "2", "2", "Why my maize leaves dey yellow", "1"] picks Pidgin, Farming,
    asks a question, then asks for the full answer by SMS. Returns each screen with its
    character count, response time, any SMS sent and any rule it breaks.
    """
    return await _dial(inputs, base_url.rstrip("/"))


@mcp.tool()
async def send_sms(text: str, base_url: str = BASE_URL) -> dict:
    """Text a question to USSD-AI's SMS number and get the reply split into SMS parts."""
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.post(f"{base_url.rstrip('/')}/api/sim/sms", json={"text": text, "phoneNumber": SIM_PHONE})
        r.raise_for_status()
        return r.json()


@mcp.tool()
def audit_screens() -> dict:
    """Check every fixed screen in all five languages: 182-character limit, GSM-7, room for answers."""
    problems, count = audit()
    return {"screens_checked": count, "ok": not problems, "problems": problems}


JOURNEYS = {
    "study_sms": ["1", "What is osmosis", "1"],
    "farming_follow_up": ["2", "Why are my cassava leaves yellow", "2", "What fertiliser should I use", "0"],
    "health_emergency": ["3", "my father is not breathing"],
    "invalid_keys": ["9", "1", "", "What is inflation", "7", "00", "0"],
}


@mcp.tool()
async def audit_flows(base_url: str = BASE_URL, languages: list[str] | None = None) -> dict:
    """Dial standard journeys in each language (English, Pidgin, Yoruba, Hausa, Igbo) and report
    every screen that breaks a phone rule, plus the slowest screen. Uses real AI answers."""
    keys = {"en": "1", "pcm": "2", "yo": "3", "ha": "4", "ig": "5"}
    results, slowest = [], {"ms": 0}
    for lang in languages or list(keys):
        for name, steps in JOURNEYS.items():
            screens = await _dial(["5", keys[lang], *steps], base_url.rstrip("/"))
            for s in screens:
                if s["ms"] > slowest["ms"]:
                    slowest = {"ms": s["ms"], "journey": f"{lang}/{name}", "pressed": s["pressed"]}
                if s["issues"]:
                    results.append({"journey": f"{lang}/{name}", "pressed": s["pressed"], "issues": s["issues"], "reply": s["reply"]})
    return {"ok": not results, "problems": results, "slowest": slowest}


if __name__ == "__main__":
    mcp.run()
