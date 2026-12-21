# Project context system

This folder is the durable working memory for the repository. Update it whenever a feature, workflow, architecture, decision, or project status materially changes.

## Read in this order

1. [PROJECT_STATUS.md](PROJECT_STATUS.md) — current verified state, active work and next action.
2. [ARCHITECTURE.md](ARCHITECTURE.md) — where code, data, assets and generated outputs live.
3. [DECISIONS.md](DECISIONS.md) — accepted user preferences and technical decisions.
4. [BACKLOG.md](BACKLOG.md) — ideas, planned work, bugs and removals.
5. [WORKFLOW_AND_TESTING.md](WORKFLOW_AND_TESTING.md) — safe change, test, review and release process.
6. [CHANGELOG.md](CHANGELOG.md) — concise milestones and important changes.

## Working rules

- Treat source code, tests, current workflow files and the latest merged commit as the implementation truth. These docs explain intent and status; they do not override code.
- Mark facts as **verified**, **inferred**, **proposed**, or **needs confirmation**. Never turn a guess into a project requirement.
- Update status and decisions in the same PR as a material change.
- Keep completed history short. Preserve the conclusion and evidence, not every failed attempt.
- Never delete a feature or generated asset until its consumers, tests, workflow references and recovery path have been checked.
- Do not merge a PR or publish generated decks without the user's explicit approval.
- Prefer small, task-focused PRs. Keep feature implementation separate from broad cleanup where practical.

## Change proposal template

For a new feature, bug fix, removal or refinement, record:

- **Problem / outcome**
- **Scope** (what changes and what must not change)
- **Affected areas**
- **Acceptance criteria**
- **Regression tests**
- **Risks / migration / rollback**
- **Status and owner**

## Status vocabulary

- **Proposed** — idea only; not approved for implementation.
- **Planned** — accepted and prioritised, not started.
- **In progress** — implementation underway.
- **In review** — PR exists; not merged.
- **Verified** — checks and relevant real-world validation passed.
- **Done** — merged and acceptance criteria verified.
- **Blocked** — requires a decision, source data or external action.
- **Deferred** — intentionally postponed.
- **Retired** — removed after dependency and migration checks.
