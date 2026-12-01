"""Screen audit: checks every fixed USSD screen in every language against the phone limits.

Run: uv run python scripts/check_screens.py
Used by the Kiro hook in .kiro/hooks/screen-audit.json and by the MCP `audit_screens` tool.
Exit code 1 (with the problems on stderr) when any screen breaks a rule in ussd-rules.md.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import gsm  # noqa: E402
from app.menus import MENUS, static_screens  # noqa: E402
from app.ussd import ANSWER_MAX  # noqa: E402


def audit() -> tuple[list[str], int]:
    problems: list[str] = []
    screens = static_screens()
    for lang, name, body in screens:
        length = gsm.gsm_length(body)
        if length > gsm.USSD_MAX:
            problems.append(f"{lang}/{name}: {length} chars, limit {gsm.USSD_MAX}")
        if not gsm.is_gsm7(body):
            bad = sorted({c for c in body if not gsm.is_gsm7(c)})
            problems.append(f"{lang}/{name}: non-GSM characters {bad}")
        if gsm.to_gsm7(body) != body:
            problems.append(f"{lang}/{name}: has accents or symbols that will be changed on the phone")
    # The answer screen must leave room for a useful answer under the options.
    for lang, m in MENUS.items():
        room = gsm.USSD_MAX - gsm.gsm_length(f"{m.invalid}\n") - gsm.gsm_length(m.options) - 1
        if room < 60:
            problems.append(f"{lang}/answer: only {room} chars left for the answer, need at least 60")
        elif room < ANSWER_MAX:
            pass  # fine: answers are fitted to the room left
    return problems, len(screens)


def main() -> int:
    problems, count = audit()
    if problems:
        print("Screen audit FAILED:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        return 1
    longest = max(static_screens(), key=lambda s: gsm.gsm_length(s[2]))
    print(
        f"Screen audit OK: {count} screens in {len(MENUS)} languages. "
        f"Longest: {longest[0]}/{longest[1]} at {gsm.gsm_length(longest[2])}/{gsm.USSD_MAX} chars."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
