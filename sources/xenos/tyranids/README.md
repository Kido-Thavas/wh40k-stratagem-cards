# Tyranids

Drop the print-tool PDF here (e.g. `tyranids.pdf`), then:

```bash
python scripts/extract_cards.py sources/xenos/tyranids/tyranids.pdf cards/tyranids
python scripts/make_backs.py tyranids
python scripts/build_deck.py tyranids --base-url <raw url>
```

Expected: ~67 stratagems, 14 detachments.
