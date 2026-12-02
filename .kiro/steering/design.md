---
inclusion: fileMatch
fileMatchPattern: "static/**"
---

# Design steering for static/

When you edit anything in `static/`, follow the project skill at `.kiro/skills/ussd-ai-ui/SKILL.md` (tokens, the 10 rules and the checks).

The short version:
- Flat colours, no gradients. SVG icons beside text, no emoji.
- The working phone is the star of the page. The guide next to it always says what to press next.
- No headline badges, no highlighted words, no equal card grids, no scroll animations.
- Run `npx impeccable detect static` after the change and fix what it reports, or say why a finding stays.
