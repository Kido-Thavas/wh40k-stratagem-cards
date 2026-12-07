# World Eaters

Drop the print-tool PDF here (e.g. `world-eaters.pdf`), then:

```bash
python scripts/extract_cards.py sources/chaos/world-eaters/world-eaters.pdf cards/world-eaters
python scripts/make_backs.py world-eaters
python scripts/build_deck.py world-eaters --base-url <raw url>
```

Expected: ~47 stratagems, 10 detachments.
