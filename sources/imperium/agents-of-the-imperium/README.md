# Agents of the Imperium

Drop the print-tool PDF here (e.g. `agents-of-the-imperium.pdf`), then:

```bash
python scripts/extract_cards.py sources/imperium/agents-of-the-imperium/agents-of-the-imperium.pdf cards/agents-of-the-imperium
python scripts/make_backs.py agents-of-the-imperium
python scripts/build_deck.py agents-of-the-imperium --base-url <raw url>
```

Expected: ~38 stratagems, 7 detachments.
