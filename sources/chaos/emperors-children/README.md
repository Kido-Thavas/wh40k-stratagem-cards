# Emperor's Children

Drop the print-tool PDF here (e.g. `emperors-children.pdf`), then:

```bash
python scripts/extract_cards.py sources/chaos/emperors-children/emperors-children.pdf cards/emperors-children
python scripts/make_backs.py emperors-children
python scripts/build_deck.py emperors-children --base-url <raw url>
```

Expected: ~55 stratagems, 11 detachments.
