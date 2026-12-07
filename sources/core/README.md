# Core

Drop the print-tool PDF here (e.g. `core.pdf`), then:

```bash
python scripts/extract_cards.py sources/core/core.pdf cards/core
python scripts/make_backs.py core
python scripts/build_deck.py core --base-url <raw url>
```

Expected: ~11 stratagems, ? detachments.
