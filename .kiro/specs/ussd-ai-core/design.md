# Design: USSD-AI core

## Overview
One FastAPI app serves three doors into the same logic:

```
Feature phone --USSD--> Africa's Talking --POST /ussd (form)--> ussd.resolve() -> ussd.render() --> "CON ..."/"END ..."
Feature phone --SMS---> Africa's Talking --POST /sms  (form)--> ai.answer(long) --> telco.send_sms()
Browser phone ---------------------------> POST /api/sim/ussd (JSON) -> same resolve/render, SMS captured in an outbox
```

## Stateless sessions
AT sends the whole chain on every request, so the server stores no session state. `resolve(chain)` replays the chain through the menu state machine and returns where the user is now. Only the current screen is rendered, so each request makes at most one AI call. This suits Vercel's serverless functions, which keep no memory between requests.

## State machine (`app/ussd.py`)
`resolve(text: str) -> State` is pure. It splits the chain on `*` and walks it:

| From | Input | To |
|---|---|---|
| MAIN | `1`–`4` | ASK(topic) |
| MAIN | `5` | LANG |
| MAIN | anything else | MAIN, flag invalid |
| LANG | `1`–`5` | MAIN with that language |
| LANG | `0` or `00` | MAIN |
| LANG | anything else | LANG, flag invalid |
| ASK | `00` | MAIN |
| ASK | blank | ASK, flag empty |
| ASK | any other text | ANSWER (question appended to the session's questions) |
| ANSWER | `1` | SMS_SENT (terminal) |
| ANSWER | `2` | ASK (follow-up, keeps earlier questions) |
| ANSWER | `0` | EXIT (terminal) |
| ANSWER | `00` | MAIN (questions cleared) |
| ANSWER | anything else | ANSWER, flag invalid |
| terminal | anything | unchanged |

`State` is a frozen dataclass: `screen`, `lang`, `topic`, `questions` (tuple), `invalid`, `empty`.

`render(state, ai, phone, outbox) -> str` is async and does the I/O:
- MAIN, LANG and ASK are static text from `menus.py`.
- ANSWER: if `safety.is_emergency(question)`, show the 112 screen. Otherwise `ai.answer(kind="short")`, then `gsm.fit(answer, 120)`, then the options.
- SMS_SENT: `ai.answer(kind="long")`, then `gsm.fit(..., gsm.SMS_MAX)` (456), then `telco.send_sms` (or the outbox), then an END screen.
- Every reply goes through `gsm.to_gsm7` and `gsm.fit(screen, 182)` as a last guard.

## AI client (`app/ai.py`)
- Gemini REST `models/{model}:generateContent` through `httpx.AsyncClient`, wrapped in `asyncio.wait_for(..., AI_TIMEOUT_SECONDS)`.
- Prompt = topic role + language instruction + length instruction + earlier questions + latest question (see `prompts.py`).
- In-memory TTL cache keyed by (kind, topic, lang, questions) to save free-tier quota.
- `AIUnavailable` is raised on timeout or HTTP error. `render` turns it into a "network is slow, press 1 to try again" `CON` screen.
- Demo mode when `GEMINI_API_KEY` is missing: canned answers, marked "(demo)".

## GSM-7 handling (`app/gsm.py`)
- `strip_markdown`: removes `**`, `#`, `_`, backticks, bullets and list numbering at line starts, and collapses whitespace.
- `to_gsm7`: NFKD-decomposes, maps known letters (`ɗ ƙ ƴ ẹ ọ ṣ` and smart quotes and dashes) to plain ones, drops combining marks, and replaces anything still outside the GSM-7 basic and extension sets with `?`. Extension characters (`{ } [ ] ~ \ | ^ €`) count as 2 characters.
- `fit(text, limit)`: cuts at the last sentence end within the limit, else the last space, then adds `..`.
- `split_sms(text)`: 1 part up to 160 characters, otherwise 153-character parts.

## Africa's Talking SMS (`app/telco.py`)
- POST `https://api.africastalking.com/version1/messaging` (live) or `https://api.sandbox.africastalking.com/version1/messaging` (when `AT_USERNAME=sandbox`), with the `apiKey` header and form fields `username`, `to`, `message` and optional `from`.
- Simulator phone numbers (`+2340000000000` to `+2340009999999`) never go to AT. Their SMS goes to the outbox returned to the browser.

## Web demo
- `GET /` serves `static/index.html`. The virtual phone keeps its own chain and posts it to `/api/sim/ussd` exactly as AT would.
- `/api/sim/ussd` returns `{reply, kind, screen, chars, ms, request, sms}`.
- A per-IP sliding-window limit (30 requests per 10 minutes) protects the AI quota.

## Error handling
| Failure | What the user sees |
|---|---|
| AI timeout or error | `CON` "Network is slow. 1 Try again 0 Exit" |
| AT SMS send fails | `END` "Could not send SMS now. Dial again to retry." |
| Malformed chain | Same menu with an "invalid choice" note |
| Simulator rate limit | HTTP 429 with a friendly message in the virtual phone |

## Testing strategy
- Unit tests for each screen and transition, with a fake AI.
- Property-based tests (Hypothesis):
  - For any chain of up to 12 random tokens, `resolve` never raises, and `render` with a fake AI that returns long, Markdown-heavy, non-Latin text always gives `CON `/`END ` + at most 182 GSM-7 characters.
  - `to_gsm7` output is always inside the GSM-7 set, and is unchanged when the input is already GSM-7.
  - `fit(text, n)` never exceeds `n`.
  - `split_sms` gives at most 3 parts for any text fitted to `gsm.SMS_MAX` (456) characters, and joining the parts gives back the text.
- API tests through FastAPI's `TestClient` for `/ussd`, `/sms` and `/api/sim/ussd`.
- `scripts/check_screens.py` walks every static screen in every language and reports length and character problems (used by the hooks and the MCP audit tool).
