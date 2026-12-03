# USSD-AI

**AI for every phone. Just dial `*384*24#`.**

USSD-AI lets anyone with a basic button phone ask an AI for help, with no data, no smartphone and no app. Dial the code, pick a topic, type a question, and get a short answer on the USSD screen. Press 1 to get the full answer by SMS.

- **Live demo:** https://ussd-ai-ng.vercel.app (a working virtual feature phone, no SIM needed)
- **Kiroween 2026 category:** Resurrection. USSD and SMS are 1990s GSM technology. We brought them back with AI.

## What it does

| | |
|---|---|
| Topics | 1 Study help, 2 Farming, 3 Health, 4 Business & money. On a real network, answers fit the caller's country, taken from their phone number. |
| Languages | English plus four West African languages to start: Pidgin, Yoruba, Hausa, Igbo |
| Doors | USSD (`POST /ussd`), SMS (`POST /sms`), browser phone (`/` and `/api/sim/*`) |
| Safety | Emergency words in all five languages show the 112 emergency number and skip the AI. Health answers are general information and always point to a clinic. |
| Phone limits | Every screen is at most 182 GSM-7 characters, every SMS answer at most 3 parts, and every reply arrives within Africa's Talking's 10-second limit. |

```
Button phone --USSD/SMS--> Mobile network --> Africa's Talking --> USSD-AI (FastAPI) --> Gemini (Groq backup)
                                                                      |
Browser phone ---------------------------------------> /api/sim/ussd -+  (same logic, SMS shown on screen)
```

The server keeps no session state. Africa's Talking sends every key pressed in the session (`text=1*What is osmosis*1`), and `app/ussd.py` replays that through a pure state machine. That is why it runs well on serverless hosting.

## Run it locally

Needs Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
cp .env.example .env           # add GEMINI_API_KEY (free at https://aistudio.google.com/apikey)
uv sync
uv run uvicorn app.main:app --env-file .env --port 8055
# open http://127.0.0.1:8055 and dial *384*24# on the virtual phone
```

Without `GEMINI_API_KEY` the app runs in demo mode with clearly marked placeholder answers.

### Test with Africa's Talking (free sandbox)
1. Create a sandbox app at https://account.africastalking.com and put `AT_USERNAME=sandbox` and its API key in `.env`.
2. Expose the server (for example `cloudflared tunnel --url http://localhost:8055`).
3. In the sandbox, create a USSD channel with callback `https://<your-url>/ussd` and an SMS callback `https://<your-url>/sms`.
4. Open the [simulator](https://developers.africastalking.com/simulator), dial your sandbox code and use it like a real phone. SMS answers arrive in the simulator inbox.

## Tests

```bash
uv run pytest                      # unit + Hypothesis property-based tests
uv run python scripts/check_screens.py   # every fixed screen in every language vs. the phone limits
```

Property-based tests (Hypothesis) generate hundreds of random sessions and messy AI replies on every run, and check that every screen starts with `CON`/`END`, fits 182 GSM-7 characters and never shows Markdown. They caught two real bugs on day one: a stray backtick getting through, and 3-part SMS answers spilling into a 4th part when a 2-character symbol fell on a part boundary.

## How Kiro was used

Everything is in [`.kiro/`](.kiro):

- **Steering** (`.kiro/steering/`): product, tech stack, structure, `ussd-rules.md` (the hard feature-phone limits Kiro reads on every prompt) and `design.md` (loaded only for the website files).
- **Spec** (`.kiro/specs/ussd-ai-core/`): 8 requirements in EARS form, a design with the full USSD state machine table, and the task list we ticked off.
- **Hooks** (`.kiro/hooks/`): run the tests on every save in `app/` or `tests/`; run the screen audit when menus or the state machine change; ask the agent to keep all five languages in step when `app/menus.py` changes; run the Impeccable design checker when the website changes.
- **Skill** (`.kiro/skills/ussd-ai-ui/`): the design rules for the website, put together from Anthropic's frontend-design skill, Impeccable and Vercel's Web Interface Guidelines. A steering file loads it whenever files in `static/` change.
- **MCP** (`mcp/ussd_sim_server.py`, registered in `.kiro/settings/mcp.json`): our own MCP server that lets Kiro dial the app like a button phone (`dial`), text it (`send_sms`), and audit every fixed screen (`audit_screens`) and every standard journey in all five languages (`audit_flows`), locally or against the live site.

The full write-up is in [`docs/KIRO-USAGE.md`](docs/KIRO-USAGE.md). Research notes and every checked fact are in [`docs/RESEARCH-LOG.md`](docs/RESEARCH-LOG.md).

## Project layout

```
app/        FastAPI app: ussd.py (state machine), gsm.py (GSM-7 tools), ai.py (Gemini + Groq backup), menus.py, safety.py, telco.py
static/     Landing page and the virtual feature phone
mcp/        MCP server for Kiro
tests/      pytest + Hypothesis
scripts/    check_screens.py
docs/       Research log, translations
```

## Notes

- Translations into Pidgin, Yoruba, Hausa and Igbo still need a native-speaker check. See [`docs/TRANSLATIONS.md`](docs/TRANSLATIONS.md).
- Answers are AI-generated general information, not medical, legal or financial advice. In an emergency call 112.
- Photos and video are from Pexels. See [`static/media/CREDITS.md`](static/media/CREDITS.md).
- All code was written during Kiroween 2026 (from 1 December 2026). No pre-existing code was used apart from the open-source libraries in `pyproject.toml`.

## Licence

[MIT](LICENSE)
