# Devpost submission text

Copy for each field of the Kiroween 2026 submission form.

## Project name
USSD-AI

## Elevator pitch (200 characters max)
Ask AI from any button phone. Dial *384*24#, pick a topic, type a question, and read the answer on screen, with the full answer by SMS. No data. English, Pidgin, Yoruba, Hausa and Igbo.

## Category
Resurrection

## Links
- Live app: https://ussd-ai-ng.vercel.app
- Code: https://github.com/emmanuelakbi/ussd-ai
- Video: (add after upload)

## Built with
python, fastapi, gemini, groq, africas-talking, ussd, sms, httpx, hypothesis, pytest, mcp, vercel, kiro, javascript, html, css

## About the project (story)

### Inspiration
Across Africa, almost everyone knows how to dial a USSD code. It is how people buy airtime, check a balance and send money, on any phone and with no data bundle. Yet the AI tools everyone talks about need a smartphone, an app and mobile data. A student revising for exams on her mother's button phone, a farmer looking at yellow cassava leaves, or a trader at a market stall cannot use them.

USSD and SMS are GSM technology from the 1990s that most of the world has written off. Kiroween's Resurrection category asked us to bring dead technology back with today's tools, so I put an AI behind the one channel every African phone already speaks.

### What it does
- **Dial `*384*24#`** and a menu appears: Study help, Farming, Health, Business & money, and Language.
- **Type a question** with the keypad. A short answer fits the USSD screen in one or two seconds.
- **Press 1** and the full answer arrives by SMS, up to 3 parts. Press 2 to ask a follow-up, with the earlier questions kept as context.
- **Five languages to start:** English plus four West African languages, Pidgin, Yoruba, Hausa and Igbo, spoken by many millions of people across the region. Menus switch straight away and the AI answers in the chosen language. Yoruba, Hausa and Igbo are written without tone marks, because one accented letter turns a 160-character SMS into a 70-character one.
- **Safety first:** emergency words such as "not breathing" or "snake bite", in all five languages, skip the AI and show the emergency number 112. Health answers are general information and always point to a clinic. The farming adviser never recommends the storage fumigants that poison families.
- **Never a dead session:** if the AI is slow, the phone gets a "Try again" screen before Africa's Talking's 10-second limit.
- **Fits the caller's country:** on a real network, the caller's country comes from their phone number (for example +234, +233 or +254), so answers use the right currency, seasons and services.
- **Text it instead:** an SMS with any question gets an SMS answer.

The website has a working button phone, so judges can try the whole flow without a SIM. Its keys type letters like a real handset (press 2 twice for B), a guide beside it always says what to press next, and a "Behind the screen" panel shows the exact request a mobile network sends, our raw `CON`/`END` reply, its length out of 182 characters, and the SMS split into parts.

### How I built it
- **Kiro, spec-first.** Requirements in EARS form, a design with the full USSD state machine, then the task list. Steering files hold the hard feature-phone limits so every change respects them. Hooks run the tests, a screen audit and a design check on save. My own MCP server lets Kiro dial the app like a button phone, locally or on the live site. Details are in `docs/KIRO-USAGE.md`.
- **Python and FastAPI** with three doors into the same logic: `/ussd` and `/sms` in Africa's Talking's format, and `/api/sim/*` for the browser phone.
- **Stateless sessions.** Africa's Talking sends every key pressed in the session, so a pure function replays it and renders only the current screen. No database, and it runs as a serverless function on Vercel.
- **Gemini 3.5 Flash-Lite** (free tier) over plain REST, with **Groq** as a backup: if Gemini has not answered within 2.5 seconds, Groq is asked as well and the first good answer wins. A hard 6.5-second limit, a small cache, and prompts written for each topic and language.
- **GSM-7 tools** that strip Markdown, fold accented letters, fit text to a screen at a sentence end, and split SMS the way the network does.

### Challenges I ran into
- **Every character counts.** 182 characters per screen, GSM-7 only, and Yoruba, Hausa and Igbo letters like ẹ, ọ, ṣ, ɗ and ƙ that would break an SMS. Property-based tests found that a "3-part" 459-character answer could spill into a 4th part, because a 2-character symbol is never split across parts.
- **Ten seconds or the session dies.** The AI call has a hard limit, and a slow answer becomes a "Try again" screen instead of a dropped session.
- **AI advice that could hurt someone.** Testing the live site in Hausa, the AI recommended Phostoxin for stored maize, a fumigant that kills people when used near homes. The farming prompt now rules it out and recommends drying grain and PICS bags. Health has a 112 emergency path that never reaches the AI.
- **Languages I cannot fully check.** I wrote the menus with care, but they still need a native speaker of each language. Words with two meanings (Hausa "suma" means fainting but also hair) are left out of the emergency list.

### Accomplishments that I'm proud of
- A real USSD flow that works end to end in five languages, with answers in under two seconds.
- 60 tests, including property-based tests that throw hundreds of random sessions at the menus on every run.
- A browser phone that behaves like a real handset, so anyone can understand USSD in ten seconds.

### What I learned
Constraints are a design tool. Writing the phone's limits down once, as steering, did more for quality than any later review. And an AI product for people without smartphones has to be safe by default, because the user has no second screen to check an answer on.

### What's next for USSD-AI
- A real short code with Africa's Talking, which already connects USSD across several African countries, starting with a pilot for one school and one farming cooperative.
- Native-speaker review of all Pidgin, Yoruba, Hausa and Igbo text, then more African languages such as Swahili, Amharic, Twi and Zulu.
- Local data the AI cannot know today: market prices, planting calendars by state, and the nearest health centre.
- Voice: the same menu over a phone call for people who cannot read.

## Kiro usage write-up
Use `docs/KIRO-USAGE.md`.

## Pre-existing work
None. All code was written during the submission period, starting 1 December 2026. Open-source libraries are listed in `pyproject.toml`. Photos and video are from Pexels (`static/media/CREDITS.md`).
