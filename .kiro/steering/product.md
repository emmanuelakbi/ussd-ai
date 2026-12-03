# Product: USSD-AI

USSD-AI lets anyone with a basic button phone ask an AI for help with no data, no smartphone and no app. They dial a short code such as `*384*55#`, pick a topic, type a question and get a short answer on the USSD screen. They can then get the full answer by SMS.

Kiroween 2026 category: **Resurrection**. USSD and SMS are 1990s GSM technology that most of the world has written off. Across Africa, people still use them every day because they work on any phone, on 2G, with no data bundle.

## Who it is for
- Students preparing for exams with no data bundle.
- Farmers asking about crop disease, planting times or fertiliser.
- People who need basic health information and where to get care.
- Traders and small business owners asking about prices, record keeping or money.

## Core experience
1. **USSD session** (`POST /ussd`, Africa's Talking format). The main menu has the topics and a language option. Each screen fits on a feature-phone display. After an answer the user can get the full answer by SMS, ask a follow-up question, or exit.
2. **SMS** (`POST /sms`). Texting any question to the number returns a longer answer of up to 3 SMS parts.
3. **Web demo** (`GET /`). A landing page with a working virtual feature phone, so judges can try the whole flow in a browser without a SIM or an Africa's Talking account. It also shows the real webhook request and the `CON`/`END` reply behind each screen.

## Languages
English plus four West African languages to start: Pidgin, Yoruba, Hausa and Igbo. More African languages come next. Menus are translated. Answers come back in the language the user picked, or the language they wrote in.

## Product rules
- Every reply must work on a feature phone: plain text, GSM-7 characters only, within the screen and SMS limits in `ussd-rules.md`.
- Health answers are general information. They always point the user to a clinic, and emergency words (bleeding, unconscious, not breathing and similar) get the emergency number 112 first.
- Never ask for or store personal data beyond the phone number Africa's Talking sends.
- If the AI is slow or down, the user gets a friendly screen with a way to try again, never a dead session.
