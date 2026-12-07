# Imperial Knights

Drop the print-tool PDF here (e.g. `imperial-knights.pdf`), then:

```bash
python scripts/extract_cards.py sources/imperium/imperial-knights/imperial-knights.pdf cards/imperial-knights
python scripts/make_backs.py imperial-knights
python scripts/build_deck.py imperial-knights --base-url <raw url>
```

Expected: ~39 stratagems, 8 detachments.
