# Chaos Daemons

Drop the print-tool PDF here (e.g. `chaos-daemons.pdf`), then:

```bash
python scripts/extract_cards.py sources/chaos/chaos-daemons/chaos-daemons.pdf cards/chaos-daemons
python scripts/make_backs.py chaos-daemons
python scripts/build_deck.py chaos-daemons --base-url <raw url>
```

Expected: ~66 stratagems, 14 detachments.
