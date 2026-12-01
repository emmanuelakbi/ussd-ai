# Project structure

```
.kiro/            Kiro steering, specs, hooks and settings (committed, never gitignored)
app/
  main.py         FastAPI app and routes: /ussd, /sms, /api/sim/*, /health, static files
  ussd.py         USSD menu state machine. Pure: (text chain, language) -> Screen
  menus.py        Menu and system strings in English, Pidgin, Yoruba, Hausa, Igbo
  prompts.py      System prompts per topic and language
  ai.py           Gemini client with time limit, cache and demo mode
  gsm.py          GSM-7 conversion, Markdown stripping, fitting text to limits, SMS splitting
  safety.py       Emergency-word check and health footer
  telco.py        Africa's Talking SMS sender and the simulator outbox
static/           Landing page and the virtual feature phone (index.html, phone.js, styles.css, media/)
mcp/              ussd_sim_server.py: MCP server that lets Kiro dial the app and audit screens
tests/            pytest + Hypothesis tests
scripts/          check_screens.py (used by the hooks)
docs/             RESEARCH-LOG.md, KIRO-USAGE.md, DEMO-SCRIPT.md, SUBMISSION.md
```

- Name tests `tests/test_<module>.py`.
- New user-facing text goes in `app/menus.py` for all five languages at once.
