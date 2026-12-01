"""Feature-phone text tools: GSM-7 conversion, Markdown stripping, length fitting, SMS splitting.

Every string that leaves the server for a phone passes through this module.
See .kiro/steering/ussd-rules.md for the limits.
"""

from __future__ import annotations

import re
import unicodedata

USSD_MAX = 182
SMS_SINGLE = 160
SMS_PART = 153
SMS_MAX_PARTS = 3
# 3 x 153 = 459, minus 3 because a 2-septet extension character is never split across parts,
# so a part can hold only 152. 456 always fits in 3 parts (found by a Hypothesis test).
SMS_MAX = SMS_PART * SMS_MAX_PARTS - SMS_MAX_PARTS  # 456

# GSM 03.38 basic set (without ESC) and extension set. Extension characters cost 2.
GSM_BASIC = set(
    "@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?"
    "¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà"
)
GSM_EXTENDED = set("^{}\\[~]|€")

# What we actually emit: plain printable ASCII (minus the backtick), newline, and a few
# currency signs. Accented letters are folded to plain ones so Yoruba, Hausa and Igbo
# read consistently (see Requirement 2.4).
_ALLOWED = (
    {chr(c) for c in range(0x20, 0x7F)} - {"`"}
) | {"\n", "£", "€", "¥"}

_MAP = {
    "‘": "'", "’": "'", "‚": "'", "‛": "'", "ʼ": "'", "´": "'",
    "“": '"', "”": '"', "„": '"',
    "–": "-", "—": "-", "‒": "-", "−": "-",
    "…": "...", "•": "-", "·": "-",
    "₦": "N", "¢": "c",
    "ɗ": "d", "Ɗ": "D", "ƙ": "k", "Ƙ": "K", "ƴ": "y", "Ƴ": "Y",
    "ŋ": "n", "Ŋ": "N", "ß": "ss", "æ": "ae", "Æ": "AE", "ø": "o", "Ø": "O",
    "ł": "l", "Ł": "L", "đ": "d", "Đ": "D", "ı": "i",
    "×": "x", "÷": "/", "°": " deg", "\u00a0": " ", "\t": " ", "\r": "",
}

_MD_PATTERNS = [
    (re.compile(r"```.*?```", re.S), " "),
    (re.compile(r"`([^`]*)`"), r"\1"),
    (re.compile(r"\[([^\]]+)\]\([^)]+\)"), r"\1"),  # [text](link) -> text
    (re.compile(r"(?m)^\s{0,3}#{1,6}\s*"), ""),  # headings
    (re.compile(r"(?m)^\s*(?:[-*+•]|\d+[.)])\s+"), ""),  # list markers
    (re.compile(r"\*\*|__|\*|#"), ""),
    (re.compile(r"(?<![A-Za-z0-9])_|_(?![A-Za-z0-9])"), ""),  # _emphasis_, keeps snake_case
    (re.compile(r"`"), ""),  # stray backticks left after the code patterns
]


def strip_markdown(text: str) -> str:
    """Remove Markdown and collapse all whitespace to single spaces."""
    for pattern, repl in _MD_PATTERNS:
        text = pattern.sub(repl, text)
    return re.sub(r"\s+", " ", text).strip()


def to_gsm7(text: str) -> str:
    """Return text using only characters every GSM phone shows, without accents."""
    out: list[str] = []
    for ch in text:
        if ch in _ALLOWED:
            out.append(ch)
            continue
        if ch in _MAP:
            out.append(_MAP[ch])
            continue
        decomposed = unicodedata.normalize("NFKD", ch)
        base = "".join(c for c in decomposed if not unicodedata.combining(c))
        if base and all(c in _ALLOWED for c in base):
            out.append(base)
        elif base and all(c in _MAP for c in base):
            out.append("".join(_MAP[c] for c in base))
        elif unicodedata.category(ch).startswith("L"):
            out.append("?")
        # Emoji, symbols and control characters are dropped.
    return "".join(out)


def is_gsm7(text: str) -> bool:
    return all(c in GSM_BASIC or c in GSM_EXTENDED for c in text)


def gsm_length(text: str) -> int:
    """Length in GSM-7 septets: extension characters count twice."""
    return sum(2 if c in GSM_EXTENDED else 1 for c in text)


def _prefix_within(text: str, limit: int) -> str:
    total = 0
    for i, c in enumerate(text):
        total += 2 if c in GSM_EXTENDED else 1
        if total > limit:
            return text[:i]
    return text


def fit(text: str, limit: int) -> str:
    """Shorten text to at most `limit` septets, cutting at a sentence end or a word."""
    if gsm_length(text) <= limit:
        return text
    if limit <= 2:
        return _prefix_within(text, limit)
    room = _prefix_within(text, limit)
    # Prefer a whole sentence if it keeps at least half the room.
    ends = [
        m.end()
        for m in re.finditer(r"[.!?]", room)
        if m.end() < len(text) and text[m.end()].isspace()
    ]
    if ends and ends[-1] >= limit // 2:
        return room[: ends[-1]].rstrip()
    cut = _prefix_within(text, limit - 2)
    space = cut.rfind(" ")
    if space >= (limit - 2) // 2:
        cut = cut[:space]
    return cut.rstrip(" ,;:-") + ".."


def split_sms(text: str) -> list[str]:
    """Split text into SMS parts the way the network does (160 single, 153 per part).

    Parts are cut by length, not at words, because the phone joins them back into one message.
    """
    if gsm_length(text) <= SMS_SINGLE:
        return [text] if text else []
    parts: list[str] = []
    rest = text
    while rest:
        chunk = _prefix_within(rest, SMS_PART)
        parts.append(chunk)
        rest = rest[len(chunk):]
    return parts


def clean_ai_text(text: str, limit: int) -> str:
    """Markdown-free, GSM-7, within `limit` septets."""
    return fit(to_gsm7(strip_markdown(text)), limit)
