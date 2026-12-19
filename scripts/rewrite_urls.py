#!/usr/bin/env python3
"""After creating your GitHub repo, point the TTS JSON files at it:
  python scripts/rewrite_urls.py YOUR_USER YOUR_REPO [branch]"""
import glob
import json
import pathlib
import sys

try:
    from .common import ROOT
except ImportError:
    from common import ROOT


def rewrite_deck_urls(root, user, repo, branch="main"):
    root = pathlib.Path(root)
    updated = []
    for name in glob.glob(str(root / "decks" / "**" / "*.tts.json"), recursive=True):
        path = pathlib.Path(name)
        with path.open(encoding="utf-8") as handle:
            deck = json.load(handle)
        relative_deck_dir = path.parent.relative_to(root / "decks").as_posix()
        for state in deck["ObjectStates"]:
            for custom_deck in state["CustomDeck"].values():
                for key in ("FaceURL", "BackURL"):
                    filename = custom_deck[key].rsplit("/", 1)[-1]
                    custom_deck[key] = (
                        f"https://raw.githubusercontent.com/{user}/{repo}/{branch}"
                        f"/decks/{relative_deck_dir}/{filename}"
                    )
        with path.open("w", encoding="utf-8") as handle:
            json.dump(deck, handle, indent=1)
        updated.append(path)
        print("updated", path)
    return updated


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(
            "usage: python scripts/rewrite_urls.py YOUR_USER YOUR_REPO [branch]"
        )
    rewrite_deck_urls(
        ROOT,
        sys.argv[1],
        sys.argv[2],
        sys.argv[3] if len(sys.argv) > 3 else "main",
    )
