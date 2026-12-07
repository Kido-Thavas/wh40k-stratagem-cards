# Necrons

Drop the print-tool PDF here (e.g. `necrons.pdf`), then:

```bash
python scripts/extract_cards.py sources/xenos/necrons/necrons.pdf cards/necrons
python scripts/make_backs.py necrons
python scripts/build_deck.py necrons --base-url <raw url>
```

Expected: ~79 stratagems, 16 detachments.
