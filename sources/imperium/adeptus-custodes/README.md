# Adeptus Custodes

Drop the print-tool PDF here (e.g. `adeptus-custodes.pdf`), then:

```bash
python scripts/extract_cards.py sources/imperium/adeptus-custodes/adeptus-custodes.pdf cards/adeptus-custodes
python scripts/make_backs.py adeptus-custodes
python scripts/build_deck.py adeptus-custodes --base-url <raw url>
```

Expected: ~49 stratagems, 15 detachments.
