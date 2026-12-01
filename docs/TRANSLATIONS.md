# Translations

Menus are in `app/menus.py` and emergency phrases in `app/safety.py`. Yoruba, Hausa and Igbo are written without tone marks or dotted and hooked letters, so they display on every GSM phone and an SMS keeps its 160-character size.

## Needs native-speaker check
These were written by the developer with AI help, not by native speakers. Before a real launch, ask a native speaker of each language to check:

- **Pidgin:** every screen in `MENUS["pcm"]`, and the emergency phrases.
- **Yoruba:** every screen in `MENUS["yo"]`. Emergency phrases: "o daku", "daku", "ko le mi", "eje ko duro", "ejo bu", "majele", "giri".
- **Hausa:** every screen in `MENUS["ha"]`. Emergency phrases: "ya suma", "ta suma", "baya numfashi", "jini baya tsayawa", "maciji ya sare", "maciji ya cije", "guba", "farfadiya".
- **Igbo:** every screen in `MENUS["ig"]`. Emergency phrases: "anaghi eku ume", "obara anaghi akwusi", "agwo tara".

## Words left out on purpose
Some short words have a second, everyday meaning, so they would raise false emergencies:
- Hausa "suma" means fainting but also hair. We match "ya suma" and "ta suma" (he or she fainted) instead.
- Igbo "nsi" means poison but also stool.
- Yoruba "ko mi" (not breathing) also appears in everyday phrases such as "ko mi ye" (I don't understand).
