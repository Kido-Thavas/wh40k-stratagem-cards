# Aeldari

Drop the print-tool PDF here (e.g. `aeldari.pdf`), then:

```bash
python scripts/extract_cards.py sources/xenos/aeldari/aeldari.pdf cards/aeldari
python scripts/make_backs.py aeldari
python scripts/build_deck.py aeldari --base-url <raw url>
```

Expected: ~95 stratagems, 20 detachments.
