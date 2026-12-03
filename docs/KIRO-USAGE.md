# How Kiro was used to build USSD-AI

USSD-AI was built in **Kiro IDE**, spec-first, between 1 and 4 December 2026 for Kiroween 2026 (Resurrection). Everything below is in the repository.

## Spec-driven development
`.kiro/specs/ussd-ai-core/` holds the spec Kiro worked from:
- `requirements.md`: 8 requirements with EARS acceptance criteria (main menu, language, asking, full answer by SMS, feature-phone limits, health safety, web demo, Kiro tooling).
- `design.md`: the architecture and the full USSD state machine as a transition table, plus the testing strategy.
- `tasks.md`: the task list, ticked off as the work landed.

The most useful decision in the spec was **stateless sessions**. Africa's Talking sends every key the user pressed in the session (`text=1*What is osmosis*1`), so the design says: replay that chain through a pure function, `resolve(text) -> State`, and render only the current screen. That one decision made the menu logic testable with generated input, and made it run on serverless hosting with no database. Writing the transition table first also meant edge cases (an empty question, `00` to go home, a wrong key, input after the session ended) were decided before any code existed, instead of being found later.

Compared with prompting freely, the spec kept the AI from drifting: every later change (a new screen, a safety rule) had a requirement number to check against.

## Steering
`.kiro/steering/` has five files:
- `product.md`, `tech.md`, `structure.md`: what the product is, the stack and its rules (no SDKs, httpx only, phone numbers masked in logs), and where things go.
- `ussd-rules.md`: the hard limits of a feature phone as a table: 182 characters per USSD screen, GSM-7 characters only, 3 SMS parts, a reply within Africa's Talking's 10 seconds, no Markdown. This was the steering file that made the biggest difference. With it loaded on every prompt, new screens and AI prompt changes came back already within the limits.
- `design.md`: loaded only when files in `static/` change (`inclusion: fileMatch`). It points to the project's design skill.

## Agent hooks
`.kiro/hooks/` has four hooks in the Kiro 1.0 JSON format:
- `tests-on-save.json`: runs the test suite (with a fast Hypothesis profile) when a file in `app/` or `tests/` is saved, and sends failures back to the agent.
- `screen-audit.json`: runs `scripts/check_screens.py` when the menus, the state machine or the GSM tools change. It checks all 91 fixed screens in five languages for length, characters and room for the answer.
- `translation-guard.json`: an agent hook. When `app/menus.py` changes, it asks the agent to keep all five languages in step and to log new strings for a native-speaker check.
- `design-lint.json`: runs the Impeccable design checker on the website when `static/` changes.

## MCP: our own server
`mcp/ussd_sim_server.py` is an MCP server (Python `mcp` 2.x) that lets Kiro use the app the way a person with a button phone would. Its config is `.kiro/settings/mcp.json`.
- `dial(inputs)`: dials `*384*24#`, presses each input in turn and returns every screen with its length, response time, any SMS sent and any rule it breaks.
- `send_sms(text)`: texts the SMS door.
- `audit_screens()`: the static audit of every fixed screen.
- `audit_flows()`: dials four standard journeys in all five languages and reports broken screens and the slowest one.

This mattered most after going live. Kiro could point the tools at the live site and check real AI answers in Hausa, Igbo and Yoruba, which I cannot read fluently. One `dial` run of a Hausa farming question returned a full SMS answer recommending **Phostoxin** (aluminium phosphide), a grain fumigant that kills families when it is used near homes. The farming prompt now rules it out, along with dichlorvos, and recommends drying grain and sealed PICS bags. The same question was then re-checked in Hausa, English and Pidgin. Without a tool that drives the real phone flow, that answer would only have been seen by a farmer.

## Property-based testing
The tests use Hypothesis for every rule a phone depends on. For example: any chain of up to 12 random key presses, with an AI reply that is long, full of Markdown or in a non-Latin script, must still give a screen that starts with `CON` or `END`, fits 182 GSM-7 characters and contains no Markdown. Other properties cover the GSM-7 converter, text fitting and SMS splitting.

On the first run, the property tests caught two real bugs that hand-written unit tests had missed:
1. A lone backtick passed through the Markdown cleaner.
2. A 459-character answer, which looks like exactly 3 SMS parts of 153, could spill into a 4th part. A 2-character GSM symbol (such as `{` or `€`) is never split across parts, so a part can hold only 152. The SMS limit is now 456 characters.

## Skill
`.kiro/skills/ussd-ai-ui/SKILL.md` is a project skill with the design rules for the website: the colour and type tokens, ten rules and the checks. I wrote it from three public design skills (Anthropic's frontend-design skill, Impeccable by Paul Bakaus, and Vercel's Web Interface Guidelines), adapted to this product. On the first design, Impeccable's checker found 23 problems, including low contrast on green buttons, 9-pixel key letters and a badge above the headline. After the redesign it finds 2, and both are kept on purpose: the phone sits on a tinted panel, and the phone screen's bottom bar has tight padding like a real handset.

## Not used
I did not use Kiro CLI, Kiro Web, Kiro Crew, custom agents or Kiro powers for this project.
