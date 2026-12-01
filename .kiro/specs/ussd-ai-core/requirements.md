# Requirements: USSD-AI core

## Introduction
USSD-AI brings AI answers to basic button phones over USSD and SMS, two GSM technologies from the 1990s. It targets students, farmers, health seekers and traders in Nigeria who have no data or no smartphone. It also ships a web demo with a virtual feature phone so anyone can try it in a browser.

## Glossary
- **AT**: Africa's Talking, the telecom gateway that forwards USSD and SMS to our server.
- **Chain**: the `text` field AT sends, holding every input in the session joined by `*`.
- **Screen**: one USSD reply, starting with `CON` (session stays open) or `END` (session closes).
- **GSM-7**: the 7-bit character set every GSM phone can show.

## Requirement 1: Main menu
**User story:** As a feature-phone user, I want a short numbered menu when I dial the code, so that I can pick what I need with one key.

#### Acceptance criteria
1. WHEN the chain is empty THE SYSTEM SHALL return a `CON` screen listing 1 Study help, 2 Farming, 3 Health, 4 Business & money, 5 Language.
2. WHEN the user enters a key that is not on the current menu THE SYSTEM SHALL show the same menu again with a one-line "invalid choice" note, and SHALL NOT end the session.
3. WHEN the user enters `00` on any screen that has options THE SYSTEM SHALL return to the main menu.

## Requirement 2: Language
**User story:** As a user who is more at home in Pidgin, Yoruba, Hausa or Igbo, I want menus and answers in my language.

#### Acceptance criteria
1. WHEN the user picks 5 on the main menu THE SYSTEM SHALL list 1 English, 2 Pidgin, 3 Yoruba, 4 Hausa, 5 Igbo.
2. WHEN the user picks a language THE SYSTEM SHALL show every later screen of that session in that language.
3. WHEN the AI answers THE SYSTEM SHALL ask for the answer in the session language.
4. THE SYSTEM SHALL write Yoruba, Hausa and Igbo without tone marks or dotted letters, so the text stays GSM-7.

## Requirement 3: Ask a question
**User story:** As a student or farmer, I want to type a question and get a short, useful answer on screen.

#### Acceptance criteria
1. WHEN the user picks a topic THE SYSTEM SHALL return a `CON` screen asking them to type their question.
2. WHEN the user submits a question THE SYSTEM SHALL ask the AI with that topic's prompt and return a `CON` screen with an answer of at most 120 characters, followed by 1 Full answer by SMS, 2 Ask more, 0 Exit.
3. WHEN the user submits an empty question THE SYSTEM SHALL ask again and SHALL NOT call the AI.
4. WHEN the user picks 2 Ask more THE SYSTEM SHALL take a follow-up question and SHALL send the earlier questions of the session to the AI as context.
5. WHEN the user picks 0 THE SYSTEM SHALL end the session with a thank-you `END` screen.

## Requirement 4: Full answer by SMS
**User story:** As a user who needs more detail than a USSD screen holds, I want the full answer sent to my phone by SMS so I can read it later.

#### Acceptance criteria
1. WHEN the user picks 1 on an answer screen THE SYSTEM SHALL generate a longer answer, send it by SMS to the session phone number, and return an `END` screen saying it was sent.
2. THE SYSTEM SHALL keep every SMS answer within 3 SMS parts (456 GSM-7 characters, see gsm.SMS_MAX).
3. WHEN AT credentials are not set THE SYSTEM SHALL put the SMS in the simulator outbox and SHALL NOT call AT.
4. WHEN someone texts a question to the SMS number THE SYSTEM SHALL reply by SMS with an answer of at most 3 parts.

## Requirement 5: Feature-phone safety limits
**User story:** As a feature-phone user, I want every screen to display properly and arrive in time.

#### Acceptance criteria
1. THE SYSTEM SHALL start every USSD reply with `CON ` or `END ` for any chain, including random or malformed input.
2. THE SYSTEM SHALL keep every USSD screen at or under 182 characters after the prefix.
3. THE SYSTEM SHALL send only GSM-7 characters in USSD screens and SMS.
4. THE SYSTEM SHALL remove Markdown from AI output.
5. WHEN the AI does not answer within the time limit or fails THE SYSTEM SHALL return a `CON` screen that offers to try again, and SHALL reply to AT within 10 seconds.

## Requirement 6: Health safety
**User story:** As someone in an emergency, I want to be told to get help immediately instead of reading AI advice.

#### Acceptance criteria
1. WHEN a question contains an emergency word or phrase (in any of the five languages) THE SYSTEM SHALL answer with Nigeria's emergency number 112 and advice to go to the nearest hospital, without calling the AI.
2. WHEN the topic is Health THE SYSTEM SHALL tell the AI to give general information only and to advise seeing a health worker.

## Requirement 7: Web demo for judges
**User story:** As a hackathon judge with no Nigerian SIM, I want to try the whole flow in my browser.

#### Acceptance criteria
1. WHEN someone opens `/` THE SYSTEM SHALL serve a landing page with a working virtual feature phone.
2. WHEN the virtual phone dials the service code THE SYSTEM SHALL run the same USSD logic used for AT, through `/api/sim/ussd`.
3. THE SYSTEM SHALL show the AT-format request and the raw `CON`/`END` reply, the character count and the response time for each screen.
4. WHEN a simulated session sends an SMS THE SYSTEM SHALL show it in the virtual phone's inbox.
5. THE SYSTEM SHALL limit simulator requests per visitor so a public demo cannot drain the AI quota.

## Requirement 8: Kiro tooling
**User story:** As the developer, I want Kiro to check feature-phone limits for me as I build.

#### Acceptance criteria
1. WHEN a Python file under `app/` is saved THE SYSTEM (Kiro hook) SHALL run the tests and report failures to the agent.
2. THE PROJECT SHALL include an MCP server that lets Kiro dial the USSD app with a list of inputs and get back every screen, plus an audit tool that flags any screen breaking Requirement 5.
