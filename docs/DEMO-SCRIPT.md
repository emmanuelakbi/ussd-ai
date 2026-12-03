# USSD-AI demo video script (target 2:40, hard limit 3:00)

Say the lines in quotes as written. "Screen" is what the video shows. "Text" is what to put on screen in the edit.

## Scene 1. Hook (0:00 to 0:08)
**Screen:** you, holding a basic button phone, landscape. If you don't have one, start on the website's phone instead.
**Text:** This phone can't open a website.

"This phone can't open a website. No apps, no data. But it can dial a code. So I put an AI behind the code."

## Scene 2. The problem (0:08 to 0:28)
**Screen:** the top of ussd-ai-ng.vercel.app, then slowly scroll to the farmer photo.

"Across Africa, almost everyone knows how to dial a USSD code. It's how we buy airtime and send money. But AI tools need a smartphone and data. A student revising for exams, a farmer, a trader in the market: many of them can't use them. USSD is phone technology from the nineties. For Kiroween's Resurrection category, I brought it back with AI. This is USSD-AI."

## Scene 3. The demo (0:28 to 1:25)
**Screen:** screen recording of the website. Do each action as you say the line.

1. Click **Dial *384*55#**.
   "You dial star three eight four star five five hash, and a menu comes up."
2. Press **5**, then **2**.
   "I'll switch to Pidgin."
3. Press **2** (Farm work). Type **Why my cassava leaves dey yellow?** and press **Send**.
   "Then ask a farming question."
4. The answer appears.
   "In a second or two, the answer is on the screen, in Pidgin, short enough for a button phone."
5. Press **1**, then **OK**, then **Read**.
   "Press 1, and the full answer comes by SMS, in three parts, the way the network sends it."
6. Scroll down to **Behind the screen**.
   "Down here you can see exactly what a real network sends us, and our reply, inside the 182-character limit."
7. Scroll back up and click **An emergency**.
   "And if someone types 'my father is not breathing', it doesn't ask the AI at all. It shows the emergency number, 112, straight away."

**Text (during step 4):** Answer in about 1 second

## Scene 4. Built with Kiro (1:25 to 2:22)
**Screen:** Kiro IDE with the project open. Click each file as you mention it.

1. Open `.kiro/specs/ussd-ai-core/design.md` and scroll to the state machine table.
   "I built it in Kiro, spec first. Before any code, Kiro and I wrote eight requirements and a state machine for every screen."
2. Open `.kiro/steering/ussd-rules.md`.
   "This steering file holds the rules of a button phone: 182 characters a screen, plain characters only, an answer in under ten seconds. Kiro reads it on every prompt."
3. Open the `.kiro/hooks` folder.
   "Hooks run the tests, check every screen in five languages, and check the website design every time I save."
4. Open `mcp/ussd_sim_server.py`.
   "I also wrote my own MCP server, so Kiro can dial the app like a button phone. When it dialled the live site in Hausa, the AI recommended Phostoxin for stored maize. That's a fumigant that kills families. That answer would have gone straight to a farmer. Now the farming adviser rules it out."
5. In the Kiro terminal, run `uv run pytest -q` and let it finish.
   "And property-based tests throw hundreds of random sessions at the menus. On the first day they caught two real bugs."

**Text (step 4):** Kiro found an unsafe answer before a farmer did.

## Scene 5. Close (2:22 to 2:40)
**Screen:** back to you with the phone, or the top of the website.
**Text:** ussd-ai-ng.vercel.app

"Next, I want to put this on a real short code with African networks, starting with one school and one farming cooperative, and add more African languages. You can try it now at ussd-ai-ng.vercel.app. No SIM needed. Thank you."

## Before you record
- Browser: hide the bookmarks bar, close other tabs, turn on Do Not Disturb, and zoom the page to 125% so the phone is easy to read.
- Do one practice run of Scene 3. The AI's wording changes a little each time, so the script never reads the answer out.
- Record the screen with Cmd + Shift + 5 (Record Selected Portion), one clip per scene. Record your voice in a quiet room, close to the mic.
- Scene 1: face a window for light and lock focus and exposure on your face. No white wall behind you.
- No music, or only a track from the YouTube Audio Library. Copyrighted music breaks the rules.
- Keep the final cut under 2:50.

## YouTube upload
- **Visibility:** Public (not Unlisted).
- **Title:** USSD-AI: ask AI from any button phone, no data (Kiroween 2026)
- **Description:**
  USSD-AI lets anyone with a basic button phone ask an AI for help. Dial *384*55#, pick a topic, type a question, and read the answer on screen, with the full answer by SMS. No data, no app. English, Pidgin, Yoruba, Hausa and Igbo.
  Built with Kiro for Kiroween 2026, Resurrection category.
  Try it: https://ussd-ai-ng.vercel.app
  Code: https://github.com/emmanuelakbi/ussd-ai
