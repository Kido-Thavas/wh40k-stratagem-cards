# Astra Militarum

Drop the print-tool PDF here (e.g. `astra-militarum.pdf`), then:

```bash
python scripts/extract_cards.py sources/imperium/astra-militarum/astra-militarum.pdf cards/astra-militarum
python scripts/make_backs.py astra-militarum
python scripts/build_deck.py astra-militarum --base-url <raw url>
```

Expected: ~65 stratagems, 13 detachments.
