# Chaos Space Marines

Drop the print-tool PDF here (e.g. `chaos-space-marines.pdf`), then:

```bash
python scripts/extract_cards.py sources/chaos/chaos-space-marines/chaos-space-marines.pdf cards/chaos-space-marines
python scripts/make_backs.py chaos-space-marines
python scripts/build_deck.py chaos-space-marines --base-url <raw url>
```

Expected: ~105 stratagems, 20 detachments.
