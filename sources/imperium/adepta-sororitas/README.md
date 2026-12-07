# Adepta Sororitas

Drop the print-tool PDF here (e.g. `adepta-sororitas.pdf`), then:

```bash
python scripts/extract_cards.py sources/imperium/adepta-sororitas/adepta-sororitas.pdf cards/adepta-sororitas
python scripts/make_backs.py adepta-sororitas
python scripts/build_deck.py adepta-sororitas --base-url <raw url>
```

Expected: ~44 stratagems, 10 detachments.
