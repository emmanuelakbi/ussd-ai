---
name: ussd-ai-ui
description: Design rules for the USSD-AI website and virtual phone. Use when changing anything in static/ (index.html, site.css, site.js, phone.css, phone.js) or making images for the Devpost page.
---

# USSD-AI UI rules

This project skill was put together on 2 December 2026 from three public design skills, adapted to this product. Content is rephrased, not copied:

- Anthropic's `frontend-design` skill: https://github.com/anthropics/skills/tree/main/skills/frontend-design
- Impeccable by Paul Bakaus (its catalogue of AI-design tells and the `npx impeccable detect` checker): https://github.com/pbakaus/impeccable
- Vercel's Web Interface Guidelines: https://vercel.com/design/guidelines

## Who the page is for and its one job
A hackathon judge, or a curious visitor, who has never used USSD. In ten seconds they should know what to press, see a real answer, and understand that the same thing works on a basic button phone. The working phone is the one memorable thing on the page. Everything else stays quiet.

## Tokens
| Name | Value | Use |
|---|---|---|
| Paper | `#ffffff` | Page background |
| Ink | `#14213d` | Text, headings |
| Muted | `#525b6e` | Secondary text (6.8:1 on white) |
| Line | `#e3e6ec` | Hairline borders |
| Leaf | `#0a7d4b` | Primary buttons and links (5.2:1 with white text) |
| Leaf tint | `#e9f5ef` | The panel the phone sits on |
| Signal | `#ffd23f` | Only for "new SMS" and the selected state |
| Alarm | `#b42318` | Only for emergencies |

- Type: Archivo (semi-expanded, 700 to 800) for headings, Atkinson Hyperlegible Next for body text (it was designed for low-vision readers, which fits a product about access). VT323 only inside the phone screen. A monospace font only for real protocol text (the request and reply).
- Radii: 8px for inputs and buttons, 14px for panels. The phone keeps its own hardware shapes.
- Depth: hairline borders. One tight shadow, only under the phone.

## Rules
1. Flat colours only. No gradients anywhere: no glows, no gradient text, no gradient scrims (use a flat semi-transparent ink layer over video and photos).
2. SVG line icons (Lucide shapes) placed beside the text they explain, inheriting the text colour. No emoji, no icon tiles.
3. No pill or eyebrow label above the headline, no highlighter or accent-coloured word inside a headline, no middle-dot strings, no em dashes in copy, no all-caps labels.
4. Numbers only where they are real: the 4 steps of a USSD session, and the menu keys 1 to 4.
5. No equal card grids. Lists are lists. Group by meaning and give the important item more space.
6. Motion only when something changes because of the visitor (a key press, a new screen, an SMS arriving). No scroll reveals, no floating badges, no hover lift. Hover changes colour only, 150ms.
7. Every control looks clickable and has a visible focus ring. Touch targets at least 44px. Inputs at least 16px so phones do not zoom.
8. The page always says what to do next. The guide next to the phone changes with every screen.
9. Copy: plain words, sentence case, active voice, specific button labels ("Ask this on the phone", not "Learn more").
10. Body text 16px or more, contrast at least 4.5:1, line length under 80 characters.

## Checks
- `npx impeccable detect static` (also run by the `design-lint` hook) and `npx impeccable detect https://ussd-ai-ng.vercel.app`.
- Screenshots at 280, 390, 768, 1280 and 1920px wide, and a sideways-overflow scan.
