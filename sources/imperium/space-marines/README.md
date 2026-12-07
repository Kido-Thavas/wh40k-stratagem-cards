# Space Marines

Drop the print-tool PDF here (e.g. `space-marines.pdf`), then:

```bash
python scripts/extract_cards.py sources/imperium/space-marines/space-marines.pdf cards/space-marines
python scripts/make_backs.py space-marines
python scripts/build_deck.py space-marines --base-url <raw url>
```

Expected: ~158 stratagems, 39 detachments.
