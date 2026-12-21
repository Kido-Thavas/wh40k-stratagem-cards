# Workflow, testing and release guide

## Standard change lifecycle

1. **Capture** the bug/idea in [BACKLOG.md](BACKLOG.md).
2. **Clarify** expected behaviour and non-goals; ask the user when requirements are missing.
3. **Inspect** current code, tests, workflow callers and output consumers before editing.
4. **Plan** the smallest safe change and define acceptance criteria.
5. **Test first** for bug fixes: add a failing regression test, implement the fix, then rerun the test.
6. **Implement** on a focused feature or fix branch. Avoid concurrent edits to the same files by different agents.
7. **Review** correctness, readability, architecture, security and performance.
8. **Verify** CI, generated files, image geometry and saved-object JSON. Run TTS manual tests when the feature changes TTS output.
9. **Document** accepted decisions, current status and any migration.
10. **Open PR** with scope, tests, screenshots/artifacts and known limitations.
11. **Wait for user approval** before merging or publishing.

## Branch and assistant collaboration

- `main` is the stable baseline.
- Use one branch per coherent change. Do not reuse a stale branch without checking its base and diff.
- Before starting, fetch the current branch head and compare it with main.
- Claude, ChatGPT and Copilot should not edit the same branch/files simultaneously. Use PRs or patches as handoff boundaries.
- The assistant leading a task should own integration and regression review; the user remains the merge/publish decision-maker.
- Branch deletion is a separate cleanup action after confirming the PR is merged/closed and no work is needed.
- Never infer that a workflow run is safe to repeat just because an earlier run failed. Inspect the failing step and the exact commit first.

## Local checks (main baseline)

Run from repository root:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m compileall -q scripts tests
python scripts/build_faction.py core --height 2048
```

The main CI workflow also parses repository JSON files. Use the CI workflow as the authoritative list of automated checks; update this document when CI changes.

## Vue renderer checks (when present on the active branch)

The renderer is a Node/Vite project under `render/`. Its README/package scripts are authoritative for exact commands. PR #25 adds Node setup, npm dependency installation and a renderer build to CI; verify the workflow and lockfile together before relying on that check.

## Generated output validation

For every affected faction, verify:
- Expected source card count versus generated face count.
- No missing or duplicated cards.
- Correct faction and detachment folder placement.
- Correct card orientation and aspect ratio; backs are not stretched.
- Sheet pixel dimensions and grid dimensions agree with saved-object JSON.
- TTS `CardID` mapping, `CustomDeck` dimensions, object `Name`, `SidewaysCard`, transforms, face/back URLs and card count are coherent.
- PNGs open successfully and are not blank, clipped, padded incorrectly or unexpectedly low resolution.
- Rebuilding the same input produces stable output, apart from intentionally versioned URLs.

## TTS manual validation

Automated JSON checks do not prove that TTS imports or displays the deck correctly. For a changed deck type:
1. Publish or host the exact images referenced by the saved-object JSON.
2. Import the saved-object JSON into TTS.
3. Check that the object spawns and has the correct number of cards.
4. Inspect front, back, orientation and alternate/zoom view.
5. Test both a one-card case and a multi-card case where applicable.
6. Change one image and rebuild/re-import to test stale texture caching if URLs are reused.
7. Record TTS version, faction, test artifact/commit and outcome.

## Pull request checklist

- [ ] Scope and acceptance criteria are clear.
- [ ] Relevant regression tests were added/updated.
- [ ] Existing features and output paths were checked for regressions.
- [ ] Python tests and compile checks pass.
- [ ] Vue build passes when renderer files changed.
- [ ] JSON, PNG geometry and saved-object checks pass.
- [ ] TTS manual validation is recorded for TTS-facing changes.
- [ ] README, TTS guide and context docs agree with implementation.
- [ ] No secrets, local caches, node_modules or unintended generated files are committed.
- [ ] Known limitations and rollback path are stated.
- [ ] User approval obtained before merge.
