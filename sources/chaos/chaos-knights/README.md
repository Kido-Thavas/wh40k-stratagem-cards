# Chaos Knights

Drop the print-tool PDF here (e.g. `chaos-knights.pdf`), then:

```bash
python scripts/extract_cards.py sources/chaos/chaos-knights/chaos-knights.pdf cards/chaos-knights
python scripts/make_backs.py chaos-knights
python scripts/build_deck.py chaos-knights --base-url <raw url>
```

Expected: ~39 stratagems, 8 detachments.
