# Genestealer Cults

Drop the print-tool PDF here (e.g. `genestealer-cults.pdf`), then:

```bash
python scripts/extract_cards.py sources/xenos/genestealer-cults/genestealer-cults.pdf cards/genestealer-cults
python scripts/make_backs.py genestealer-cults
python scripts/build_deck.py genestealer-cults --base-url <raw url>
```

Expected: ~57 stratagems, 12 detachments.
