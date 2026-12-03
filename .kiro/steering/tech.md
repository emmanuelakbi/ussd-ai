# Tech stack and standards

- **Language:** Python 3.12+ (developed on 3.14). Use type hints everywhere.
- **Web framework:** FastAPI, served by Uvicorn locally and as a Vercel Python function in production.
- **HTTP client:** `httpx` (async). Call the Gemini REST API and the Africa's Talking REST API directly. Do not add their SDKs; they make the Vercel bundle heavier.
- **AI:** Google Gemini REST API, model from `GEMINI_MODEL` (default `gemini-3.5-flash-lite`, free tier). Groq (`openai/gpt-oss-20b`, free tier, OpenAI-style REST) is the backup: it is asked as well when Gemini has not answered after `AI_HEDGE_SECONDS` (2.5), and the first good answer wins. See `docs/RESEARCH-LOG.md` R3 and R18.
- **Telecom:** Africa's Talking USSD and SMS. Use the sandbox when `AT_USERNAME=sandbox`.
- **Tests:** `pytest` and `hypothesis` (property-based tests for every reply limit). Run `uv run pytest -q`.
- **Package manager:** `uv`. Keep `requirements.txt` in step with `pyproject.toml`, because Vercel installs from `requirements.txt`.
- **Frontend:** a single static page (`static/index.html` plus plain JS and CSS). No build step and no framework.

## Settings (environment variables, never in code)
| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Google AI Studio key. Without it the app runs in demo mode with canned answers clearly marked "demo". |
| `GEMINI_MODEL` | Optional model override. |
| `GROQ_API_KEY`, `GROQ_MODEL` | Groq backup key and optional model override. Without the key, Gemini runs alone. |
| `AT_USERNAME`, `AT_API_KEY` | Africa's Talking credentials for sending SMS. Without them, SMS is shown on screen and not sent. |
| `AT_SENDER_ID` | Optional sender ID or short code. |

## Coding rules
- Keep the USSD menu logic in pure functions with no I/O, so it can be tested with thousands of generated inputs.
- All text leaving the server for a phone goes through `app/gsm.py` (`to_gsm7`, `fit`).
- The AI call has a hard time limit (`AI_TIMEOUT_SECONDS`, default 6.5) so the USSD reply always beats Africa's Talking's 10-second limit.
- Never log full phone numbers. Mask them to the last 4 digits.
- Strip Markdown from AI output (`*`, `#`, `_`, backticks, bullets) before fitting it to a screen.
