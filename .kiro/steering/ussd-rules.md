# Feature-phone limits (hard rules)

These limits come from GSM and from Africa's Talking. Breaking one means a real phone shows garbage, cuts the text, or drops the session.

| Rule | Limit | Where it is enforced |
|---|---|---|
| USSD screen length | At most **182 characters** after the `CON `/`END ` prefix (GSM USSD limit) | `app/ussd.py` via `gsm.fit` |
| USSD answer text on the answer screen | At most **120 characters**, so the options still fit | `app/ussd.py` |
| Characters | GSM-7 basic set only. Yoruba, Hausa and Igbo letters with dots or tone marks are converted to plain letters (`ẹ`→`e`, `ọ`→`o`, `ṣ`→`s`, `ɗ`→`d`, `ƙ`→`k`). A single non-GSM character switches an SMS to UCS-2 and cuts it from 160 to 70 characters. | `app/gsm.py` |
| SMS part | 160 characters for one part, 153 per part when split | `gsm.split_sms` |
| SMS answer | At most **3 parts** (456 characters: a 2-character symbol is never split across parts) | `app/main.py` /sms and the "full answer by SMS" option |
| Reply prefix | Every USSD reply starts with `CON ` or `END ` | `app/ussd.py` |
| Response time | Under 10 seconds end to end. AI time limit 6.5 seconds. | `app/ai.py` |
| No Markdown | No `*`, `#`, `_`, backticks or bullet symbols in any reply | `gsm.strip_markdown` |

When you change `app/ussd.py`, `app/menus.py` or `app/gsm.py`, run the screen audit: `uv run python scripts/check_screens.py`.
