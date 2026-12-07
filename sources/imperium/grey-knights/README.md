# Grey Knights

Drop the print-tool PDF here (e.g. `grey-knights.pdf`), then:

```bash
python scripts/extract_cards.py sources/imperium/grey-knights/grey-knights.pdf cards/grey-knights
python scripts/make_backs.py grey-knights
python scripts/build_deck.py grey-knights --base-url <raw url>
```

Expected: ~53 stratagems, 11 detachments.
