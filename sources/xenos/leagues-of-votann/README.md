# Leagues of Votann

Drop the print-tool PDF here (e.g. `leagues-of-votann.pdf`), then:

```bash
python scripts/extract_cards.py sources/xenos/leagues-of-votann/leagues-of-votann.pdf cards/leagues-of-votann
python scripts/make_backs.py leagues-of-votann
python scripts/build_deck.py leagues-of-votann --base-url <raw url>
```

Expected: ~59 stratagems, 12 detachments.
