# T'au Empire

Drop the print-tool PDF here (e.g. `tau-empire.pdf`), then:

```bash
python scripts/extract_cards.py sources/xenos/tau-empire/tau-empire.pdf cards/tau-empire
python scripts/make_backs.py tau-empire
python scripts/build_deck.py tau-empire --base-url <raw url>
```

Expected: ~39 stratagems, 9 detachments.
