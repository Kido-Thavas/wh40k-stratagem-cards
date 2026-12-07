# Drukhari

Drop the print-tool PDF here (e.g. `drukhari.pdf`), then:

```bash
python scripts/extract_cards.py sources/xenos/drukhari/drukhari.pdf cards/drukhari
python scripts/make_backs.py drukhari
python scripts/build_deck.py drukhari --base-url <raw url>
```

Expected: ~62 stratagems, 14 detachments.
