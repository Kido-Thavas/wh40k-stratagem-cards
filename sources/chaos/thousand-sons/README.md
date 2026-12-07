# Thousand Sons

Drop the print-tool PDF here (e.g. `thousand-sons.pdf`), then:

```bash
python scripts/extract_cards.py sources/chaos/thousand-sons/thousand-sons.pdf cards/thousand-sons
python scripts/make_backs.py thousand-sons
python scripts/build_deck.py thousand-sons --base-url <raw url>
```

Expected: ~57 stratagems, 12 detachments.
