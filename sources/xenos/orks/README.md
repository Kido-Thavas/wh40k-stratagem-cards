# Orks

Drop the print-tool PDF here (e.g. `orks.pdf`), then:

```bash
python scripts/extract_cards.py sources/xenos/orks/orks.pdf cards/orks
python scripts/make_backs.py orks
python scripts/build_deck.py orks --base-url <raw url>
```

Expected: ~48 stratagems, 17 detachments.
