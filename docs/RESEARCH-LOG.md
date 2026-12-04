# USSD-AI research log

Every fact we checked while planning and building, with the date, the source and what it means for the project. Newest entries go at the bottom of each section.

## R1. Kiroween 2026 rules (checked 2026-12-01)

Source: https://kiroween.devpost.com/rules and https://kiroween.devpost.com/details/credit-info (read in Chrome; plain fetches get HTTP 403).

| Fact | Value | What it means for us |
|---|---|---|
| Submission deadline | Fri 4 Dec 2026, 2:00 pm PT = **11:00 pm WAT** | The Google AI chat said 10 pm WAT. That was wrong. Aim to submit by 6 pm WAT anyway. No late entries, no edits after the deadline. |
| Credit request deadline | Tue 1 Dec 2026, 12:00 pm PT = **9:00 pm WAT** | 4,000 free Kiro credits. Needs Devpost registration, Kiro user ID, a 2–3 sentence project description naming one category, then an ID check (selfie + government ID). Review takes up to 48 business hours and the code comes up to 3 business days after the ID check, and codes must be redeemed by Fri 4 Dec. The code may arrive too late, so the build must not depend on it. |
| Categories | Resurrection, Frankenstein, Skeleton Crew, Costume Contest | We enter **Resurrection**: "Bring your favorite dead technology back to life. Reimagine obsolete tech with today's innovations." |
| Eligibility | Nigeria is not on the excluded list | OK to enter. Teams of up to 3 are allowed. |
| Must be new | Built after 30 Oct 2026, disclose any pre-existing code | Everything in this repo is new, started 1 Dec 2026. |
| Repo | Public GitHub repo, open-source licence visible in the About section, `/.kiro` folder at the root and never gitignored | MIT licence. `.kiro/` committed. |
| App URL | A working URL judges can use free until 29 Jan 2027 | The site must keep working through the judging period, so we need free hosting that does not sleep and an AI key with a free tier. |
| Video | Under 3 minutes, public on YouTube, no copyrighted music | Record on Friday. Use royalty-free or no music. |
| Write-up | How Kiro was used: IDE/CLI/Web/Crew, custom agents, hooks, specs, steering, MCP, property-based testing, powers | We plan to show steering, a spec, hooks, our own MCP server, and property-based tests (Hypothesis). |
| Judging | Stage 1 pass/fail on theme and Kiro use. Stage 2: Impact, Technical use of Kiro, Design, Innovation, Presentation, 20% each | Design and the video together are 40% of the score, so the web demo needs to look polished. |
| Bonus prizes | Blog post (top 100), Social Blitz (#KiroweenHackathon26 at the start of the post), Best Demo, Startup, Student, Kiro Crew app | The blog post and social post are cheap extras for Friday. |

## R2. Africa's Talking USSD (checked 2026-12-01)

Source: https://developers.africastalking.com/docs/ussd/overview and /docs/ussd/handle_sessions (read in Chrome; curl gets HTTP 403).

- Africa's Talking (AT) sends a form-encoded POST to our callback with `sessionId`, `phoneNumber`, `networkCode`, `serviceCode` and `text`.
- `text` is empty on the first request. After that it holds **every input in the session joined with `*`**, for example `1*What is osmosis`. So the server can work out where the user is from `text` alone, without storing anything.
- The reply is plain text. It starts with `CON` (keep the session open) or `END` (close it).
- **Our app must answer within 10 seconds.** The Google AI chat said 20–30 seconds. That was wrong. So the AI call needs a hard time limit of about 6–7 seconds and a friendly fallback screen.
- A web simulator exists at https://developers.africastalking.com/simulator (needs an AT sandbox account). It is free, so the real AT test is still free.

## R3. Google Gemini API free tier (checked 2026-12-01)

Source: https://aistudio.google.com/docs/pricing (ai.google.dev/gemini-api/docs/pricing redirects there).

- **`gemini-2.5-flash`, the model the Google AI chat suggested, is deprecated.** From 1 Dec 2026, calls to it are routed to `gemini-3.5-flash-lite` and billed at that model's rates.
- Models with a free tier today: `gemini-3.5-flash-lite` ("optimized for high-volume agentic tasks, translation, and simple data processing"), `gemini-3.8-flash`, `gemini-4-hydrogen`.
- Not free: `gemini-4-carbon`, `gemini-4-argon`, `gemini-4-neon`.
- Decision: use `gemini-3.5-flash-lite` by default (fast, free, good at translation, which matters for Pidgin, Yoruba, Hausa and Igbo). The model name is a setting (`GEMINI_MODEL`), so we can switch to `gemini-3.8-flash` without code changes.
- Free-tier limits per minute and per day are shown in AI Studio, not on the public page. Unverified. We cache repeated questions to stay well under them.

## R4. What already exists (from the Google AI chat, not re-checked)

- SMS-to-AI bots on Twilio or AT and old Wikipedia-over-SMS services exist. Rules only require new code, so this does not block us.
- No Kiroween 2025 winner used USSD. Resurrection winners were Faxi (fax for seniors) and Dark Ledger (COBOL payroll on Base).
- Unverified: we did not open the Kiroween 2026 project gallery to check for USSD entries.

## R5. Hosting (checked 2026-12-01)

- Vercel CLI is installed and signed in as `emmanuelakbi` on this Mac. GitHub CLI is signed in as `emmanuelakbi`.
- Vercel runs FastAPI as a Python function. It does not sleep like Render's free tier, which can take about 50 seconds to wake, far beyond the 10-second USSD limit.
- Serverless functions do not keep memory between requests. Our design keeps no session state on the server (see R2), so this is fine.

## R7. Africa's Talking SMS sending (checked 2026-12-01)

Source: https://developers.africastalking.com/docs/sms/sending/bulk and /docs/sms/sending/bulk_(legacy)

- The new JSON endpoint `version1/messaging/bulk` says its sandbox is "coming soon". It also requires a sender ID.
- The legacy form endpoint works in both places: live `https://api.africastalking.com/version1/messaging` and sandbox `https://api.sandbox.africastalking.com/version1/messaging`. Fields: `username`, `to`, `message`, optional `from`. Header: `apiKey`. We use this one.
- Success status codes per recipient: 100 Processed, 101 Sent, 102 Queued. 405 means insufficient balance and 406 means the user is blacklisted.

## R8. Local machine notes (checked 2026-12-01)

- Port 8000 on this Mac is taken by Docker, so the local server runs on **8055**.
- The `mcp` Python package is now version 2.x. `FastMCP` was renamed to `MCPServer` (`from mcp.server.mcpserver import MCPServer`).

## R9. Vercel and FastAPI (checked 2026-12-01)

Source: https://vercel.com/docs/frameworks/backend/fastapi

- Vercel finds a FastAPI instance named `app` in `app.py`, `index.py`, `server.py`, `main.py`, `wsgi.py` or `asgi.py`, at the root or inside `src/` or `app/`. Our `app/main.py` qualifies. We also set `[tool.vercel] entrypoint = "app.main:app"` in `pyproject.toml` to be explicit.
- Dependencies can come from `pyproject.toml` or `requirements.txt`. `app.mount()` static files are supported.

## R10. Website checks (checked 2026-12-01)

- Design A "Market Day" chosen by the owner on 2026-12-01.
- No sideways scrolling at 280, 320, 360, 390, 430, 768, 1024, 1280 and 1920 px wide. The phone is upright (not tilted) below 640 px so it fits a 280 px folded-phone screen.
- Chrome delays lazy-loaded images in background tabs. Screenshots taken that way show blank photo cards, but the images load normally in a visible tab.
- Photos converted to WebP: 2.7 MB of JPEG became about 1.1 MB.

## R11. Going live (checked 2026-12-02)

- **Live address: https://ussd-ai-ng.vercel.app** (Vercel project `ussd-ai`, team "aikeedo's projects"). `ussd-ai.vercel.app` already belongs to someone else's app (a Kenyan "AI Assistant" USSD demo), so we do not use it. `ussd-ai-topaz.vercel.app` also points to our site.
- The project is connected to the GitHub repo, so every push to `main` deploys by itself.
- Per-deployment addresses (`ussd-xxxx-aikeedos-projects.vercel.app`) ask for a Vercel login. The production addresses above are public.
- Gemini key: created 2026-12-01 in Google AI Studio, project "Gemini API" (`gen-lang-client-0872399847`, **free tier, no billing**), stored only in `.env` (git-ignored) and as a Vercel secret. The AI Studio dialog defaults to the "Elementor Map API" project, which has billing on; we switched it. A first key was shown in a tool log by mistake and deleted straight away.
- Live speed: menus answer instantly, AI screens in 0.6 to 1.8 seconds. The MCP `audit_flows` tool dialled 4 journeys in all 5 languages on the live site: no broken screens, slowest 1.1 s.
- **Safety finding:** asked in Hausa how to protect stored maize, the AI recommended Phostoxin (aluminium phosphide), a fumigant that kills people when used near homes. The farming prompt now rules out aluminium phosphide and dichlorvos (Sniper/DDVP) and prefers drying and PICS hermetic bags. Re-tested in Hausa, English and Pidgin: the chemicals now appear only as warnings ("do not use").
- When Pidgin was chosen but the question was typed in English, the full SMS answer came back in standard English. The language rule now says to reply in the chosen language even for English questions, with a short Pidgin style note. Re-tested Pidgin and Igbo: both now answer in the chosen language.
- Browser checks need Chrome in front: when the Chrome window was hidden behind other windows, the page's timers paused and the demo journey froze half-way. Real visitors have the tab in front, so this only affects automated checks.
- Rate limiting is per server instance. On Vercel each instance has its own count, so the limit is looser than 60 AI answers per 10 minutes per visitor. Free-tier Gemini quota numbers are not public; watch AI Studio > Usage during judging.

## R12. Design skills and the redesign (checked 2026-12-02)

Owner's brief: intuitive, easy to pick up, must not look "vibe coded".

Sources read:
- Anthropic `frontend-design` skill (https://github.com/anthropics/skills/tree/main/skills/frontend-design): ground the design in the subject, spend boldness in one place, and avoid the common generated looks (accent word in the headline, all-caps eyebrows, equal card grids, scroll-reveal on every section).
- Impeccable by Paul Bakaus (https://github.com/pbakaus/impeccable), about 85,500 GitHub stars in Oct 2026. Subframe tested four design skills on one page and only Impeccable changed the design itself (https://www.subframe.com/tips/best-claude-code-skills-for-ui-design, 24 Oct 2026). Its free `npx impeccable detect` checker needs no API key.
- Vercel Web Interface Guidelines (https://vercel.com/design/guidelines): focus rings, 44px touch targets, labelled inputs, reduced motion, pause control for autoplay video.
- Merged list of generated-UI tells: https://github.com/nattergabriel/frontend-craft/blob/main/skills/frontend-craft/references/slop-tells.md

What we did:
- Wrote a project skill, `.kiro/skills/ussd-ai-ui/SKILL.md`, from those sources (rephrased), a design steering file that loads for `static/**`, and a `design-lint` hook that runs `npx impeccable detect static` on save.
- **Impeccable found 23 problems on the old page** (low contrast on green buttons and coloured chips, 9px key letters, an eyebrow chip above the headline, Inter as the main font, a card inside a card, a striped gradient on the phone screen). **The new page has 1**: the phone sitting on its tinted panel, kept on purpose because the phone is a separate object.
- New page: flat colours, no gradients or emoji, Archivo headings, Atkinson Hyperlegible Next body text, a step-by-step guide beside the phone that always says what to press next and offers the menu options as buttons, letter typing on the keys like a real phone (press 2 twice for B, # for abc/123), a language switcher that shows the real menus, and a pause button on the video.
- Checked with no sideways scrolling at 280, 320, 360, 390, 430, 768, 1024, 1280 and 1920 px.

## R13. Free Kiro credits after the deadline (checked 2026-12-02, 22:15 WAT)

- Devpost's registration email (2 Dec, 21:58 WAT) is the standard welcome. It still says "request 4,000 free Kiro credits by December 1 at 12:00 PM PT", which had already passed.
- The credits page (https://kiroween.devpost.com/details/credit-info) still lists 1 Dec, 12:00 PM PT as the last day to request, and only requests sent before the cutoff are still reviewed. The Updates page has no extension.
- Conclusion: no free credits for us. Even a late request would need a 48-business-hour review and an ID check before the 4 Dec redemption deadline.

## R14. A real USSD code in Nigeria: cost and requirements (checked 2026-12-02)

Sources: https://help.africastalking.com/en/articles/2298228-how-do-i-get-a-ussd-code-in-nigeria, https://help.africastalking.com/en/articles/8167106-ussd-nigeria and its two rate cards ("Shared USSD Nigeria - 2025.pdf", "Dedicated USSD Nigeria - 2025.pdf"), https://help.africastalking.com/en/articles/1162965-what-are-the-different-types-of-ussd-codes

- **Free option:** only the Africa's Talking sandbox and its web simulator. Nothing free works on a real SIM.
- **Africa's Talking code format:** `*384*` is their shared code on postpaid mode and `*483*` on prepaid mode, followed by a channel number given to you. So our `*384*55#` is in their format, but channel 55 is not ours: a real one would be assigned.
- **Shared code (cheapest real option):**
  - Set-up: free. Live on MTN, Airtel, Glo and 9mobile in about 1 working day (the help page) or 24 to 48 hours (the other page).
  - Monthly maintenance: NGN 53,750 + 7.5% VAT (about NGN 57,800).
  - Compulsory deposit: NGN 100,000 for session costs and fees.
  - Documents: a Certificate of Incorporation, a letter of request and a valid ID. **A registered company is required.**
  - Per session: on MTN the code owner pays NGN 6.5 to 7.5 per 20 seconds, and the session is free to the user. On Airtel, Glo and 9mobile the user pays the network (Airtel NGN 4.89 and 9mobile NGN 4.50 per 20 seconds, Glo NGN 10 per 120 seconds), and the owner pays Africa's Talking NGN 0.9 to 2.0.
- **Dedicated code (own short code):** NGN 11,500 to the NCC, about NGN 200,000 + VAT to Africa's Talking for acquisition and integration, NGN 500,000 + VAT for the MTN connection, NGN 70,000 + VAT a month, minimum session purchases, plus the NCC's own licence and renewal fees.
- **What it means for us:** not needed for Kiroween, because judges use the website. A real code costs about NGN 158,000 to start (one month plus the deposit) and needs a registered company. It belongs in a pilot after the hackathon. SMS costs per message were not checked.

## R15. Decision: Africa, not only Nigeria (2026-12-03)

- The owner asked to present USSD-AI as a product for Africa, not Nigeria. Site copy, Devpost text, the video script, steering and the spec now say Africa.
- The AI prompts no longer assume Nigeria. On a real network the caller's country comes from the phone number's calling code (`app/prompts.py`, `country_from_phone`), so currency, seasons and services fit that country. Browser test numbers carry no country, so answers stay Africa-wide.
- The five starting languages stay: English plus four West African languages. More African languages (for example Swahili) are a next step.
- Kept on purpose: the Devpost "Country of Residence" stays Nigeria because it is a legal eligibility fact. The research entries above stay as written because they record Nigerian prices and rules that were checked.

## R16. Service code changed to *384*24# (2026-12-03)

- Owner's choice. On a phone keypad 2 is A and 4 is I, so the code reads "*384*AI#", which is easier to remember than *384*55#.
- `*384*` is Africa's Talking's shared code; the channel (24) is what we request. On the live network a channel depends on availability (see R14).
- The video script (`docs/DEMO-SCRIPT.md`) is kept out of the public repo at the owner's request (git-ignored).

## R17. Africa's Talking sandbox account (checked 2026-12-03)

- Account created and email verified. A sandbox API key works: a sandbox SMS to a Nigerian-format number was accepted (status 101, play-money cost NGN 2.20). Made-up numbers such as +2348000000024 are rejected with 404 UnsupportedNumberType.
- **Creating a USSD channel is still blocked.** The dashboard keeps showing "Your account is not fully active yet; Interact with our APIs to activate it", and the Create Channel form sends no request at all (the form is valid). The help page (https://help.africastalking.com/en/articles/11401519-how-do-i-verify-my-account) says an app you own must interact with the API, for example a top-up, airtime or an SMS with a Sender ID. A sandbox SMS did not activate it within a few minutes, so it probably needs a live-app interaction (costs money) or more time.
- The sandbox key (`AT_USERNAME=sandbox`, `AT_API_KEY`) is in `.env` (git-ignored) and in Vercel Production as a secret, so SMS answers to real-format numbers go to the sandbox, never to real phones.

## R18. Gemini slowdown and the Groq backup (checked 2026-12-03)

- On 3 Dec, `gemini-3.5-flash-lite` answers took 5 to 35 seconds (they took 0.6 to 1.8 seconds on 2 Dec). There were no thinking tokens; the free tier was simply slow. `gemini-3.8-flash`, `gemini-4-hydrogen` and `gemini-3.1-flash-lite` returned 503 "high demand". `thinkingBudget: 0` is rejected as an invalid argument on this model.
- Result on the site: "Full answer by SMS" failed with the 6.5-second limit.
- Groq free tier (https://console.groq.com): this key can use `openai/gpt-oss-20b`, `openai/gpt-oss-120b` (rate limited for this org) and `qwen/qwen3.8-27b`; the Llama models are not available. Published free limits for these models: 30 requests a minute, 1,000 a day, 200,000 tokens a day (https://blog.laozhang.ai/en/posts/groq-api-free-tier, Nov 2026; not checked on Groq's own page). `gpt-oss-20b` answered in 0.8 to 0.9 seconds.
- Change: Gemini goes first; if it has not answered after 2.5 seconds (or fails), Groq is asked too and the first good answer wins (`app/ai.py`). Measured: every answer within 3.3 seconds.
- Groq's Yoruba looked weaker than Gemini's in one health answer. Native-speaker review (docs/TRANSLATIONS.md) matters more now.
- The key is named "USSD-AI Kiroween", expires 3 Mar 2027 (after judging ends 29 Jan 2027), and is stored only in `.env` and as a Vercel secret.

## R19. Taste skill check (2026-12-04)

Source: https://github.com/leonxlnx/taste-skill (tasteskill 2.5.1, MIT). Run locally from a clone: `copy-lint.mjs` and `consistency.mjs` (headless Chrome at 1440 and 390).
- Copy: 0 FAIL, 0 WARN.
- Browser check: 81 FAIL on the first run. Fixed the ones that change quality: body text contrast (now 7:1+), focus rings that were too faint, captions under pictures, the photo credit moved to the footer, one size per heading level, a hero entrance on load, button step and press, photo zoom inside its frame, a duplicate Dial button. Now 62 FAIL.
- The rest are rules of Taste's own page system: one section per full screen at 1440x900, a picture in every section, full-bleed bands, its starter's nav and footer. Meeting them means rebuilding the site on Taste's starter. Not done on deadline day; a candidate for after the hackathon.

## R20. Submitted (2026-12-04, about 11:30 WAT)

- Devpost shows USSD-AI as SUBMITTED for Kiroween 2026, category Resurrection. Video: https://youtu.be/hiryRs_o79A (public, 2:57).
- Rules: after the deadline (4 Dec, 2:00 pm PT / 11:00 pm WAT) do not change the repo, video, app or linked materials until winners are announced (about 3 Feb 2027). Judging runs 16 Dec 2026 to 29 Jan 2027. Keep the live site, the Gemini and Groq keys (Groq expires 3 Mar 2027) and Vercel running until then. Work after the deadline goes in a fork or another branch.

## R6. Kiro hook file format (checked 2026-12-01)

Source: https://kiro.dev/docs/hooks/ and https://kiro.dev/docs/hooks/types/

- Since Kiro IDE 1.0, each hook file is `.kiro/hooks/<id>.json` with `{"version": "v1", "hooks": [...]}`. Triggers are PascalCase (`PostFileSave`, `Stop`, `PreToolUse`, ...). An action is `{"type": "command", "command": ...}` or `{"type": "agent", "prompt": ...}`.
- A command hook's stdout goes to the agent on exit code 0. On any other exit code its stderr is sent to the agent as an error.
