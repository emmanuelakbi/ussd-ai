"""Emergency check. Emergency questions get the 112 emergency number, never AI advice (Requirement 6)."""

from __future__ import annotations

import re

from app.gsm import to_gsm7

# Phrases are matched on lower-case, accent-free text, on word boundaries.
# Non-English phrases need a native-speaker check: see docs/TRANSLATIONS.md.
EMERGENCY_PHRASES: dict[str, list[str]] = {
    "en": [
        "unconscious", "not breathing", "cant breathe", "can't breathe", "cannot breathe",
        "stopped breathing", "chest pain", "heart attack", "stroke", "seizure", "convulsion",
        "convulsing", "fainted", "passed out", "poisoned", "drank poison", "snake bite",
        "snakebite", "bitten by a snake", "suicide", "kill myself", "end my life", "overdose",
        "choking", "heavy bleeding", "bleeding heavily", "bleeding a lot", "won't stop bleeding",
        "wont stop bleeding", "severe burn", "badly burned",
    ],
    "pcm": [
        "no dey breathe", "no fit breathe", "e don faint", "don faint", "blood no gree stop",
        "blood no dey stop", "wan kill myself", "snake bite am", "snake bite me", "chest dey pain",
        "drink poison",
    ],
    # Short words with a second everyday meaning are left out on purpose
    # (Hausa "suma" also means hair, Igbo "nsi" also means stool).
    "yo": ["o daku", "daku", "ko le mi", "eje ko duro", "ejo bu", "majele", "giri"],
    "ha": [
        "ya suma", "ta suma", "baya numfashi", "ba ya numfashi", "jini baya tsayawa",
        "jini ba ya tsayawa", "maciji ya sare", "maciji ya cije", "guba", "farfadiya",
    ],
    "ig": ["anaghi eku ume", "anaghi iku ume", "obara anaghi akwusi", "agwo tara"],
}

_PATTERN = re.compile(
    r"(?<![a-z])(?:"
    + "|".join(
        sorted(
            {re.escape(p) for phrases in EMERGENCY_PHRASES.values() for p in phrases},
            key=len,
            reverse=True,
        )
    )
    + r")(?![a-z])"
)


def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", to_gsm7(text).lower()).strip()


def is_emergency(text: str) -> bool:
    return bool(_PATTERN.search(normalise(text)))
