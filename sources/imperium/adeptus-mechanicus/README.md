# Adeptus Mechanicus

Drop the print-tool PDF here (e.g. `adeptus-mechanicus.pdf`), then:

```bash
python scripts/extract_cards.py sources/imperium/adeptus-mechanicus/adeptus-mechanicus.pdf cards/adeptus-mechanicus
python scripts/make_backs.py adeptus-mechanicus
python scripts/build_deck.py adeptus-mechanicus --base-url <raw url>
```

Expected: ~63 stratagems, 13 detachments.
