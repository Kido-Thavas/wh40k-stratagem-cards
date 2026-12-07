# Death Guard

Drop the print-tool PDF here (e.g. `death-guard.pdf`), then:

```bash
python scripts/extract_cards.py sources/chaos/death-guard/death-guard.pdf cards/death-guard
python scripts/make_backs.py death-guard
python scripts/build_deck.py death-guard --base-url <raw url>
```

Expected: ~57 stratagems, 13 detachments.
