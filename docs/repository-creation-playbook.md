# GitHub Repository Creation Playbook

A reusable guide for turning an idea into a maintainable GitHub repository. Adapt
the checklist to the project; a small script does not need the same structure as
a public web service.

## 1. Shape the idea before creating files

Write down:

- **Problem:** Who has the problem, and what are they trying to do?
- **First useful outcome:** What is the smallest working version that proves the idea?
- **Users and access:** Personal, team, public, or private? Does it handle user data?
- **Constraints:** Platform, language/runtime, budget, dependencies, licenses, and
  external services.
- **Out of scope:** What should the first version deliberately not include?

Turn this into a short README draft before building. If the audience, intended
behavior, or data source is unclear, resolve that before selecting infrastructure.

## 2. Choose a sensible repository shape

Pick a stack based on the problem and the maintainer's ability to support it.
Prefer a familiar, well-supported toolchain over a fashionable one. Keep the
initial architecture simple; add services and abstractions only when a concrete
need appears.

Decide early:

- Repository name, visibility, owner, and default branch.
- The source-of-truth location for code, configuration, and data.
- Which outputs are generated, reproducible, and safe to commit.
- Whether the project needs a package, application, library, automation, or
  documentation-only structure.
- Whether it needs a license. Do not assume that public code is automatically
  licensed for reuse; choose a license that matches the owner's intent.

## 3. Establish the baseline

Add the pieces that make the project understandable and safe to work on:

- `README.md`: purpose, status, prerequisites, setup, usage, examples, and support.
- A suitable `LICENSE`, if the owner intends to grant reuse rights.
- `.gitignore` for local environments, secrets, caches, and large reproducible
  outputs.
- Dependency and runtime version declarations, with a lockfile where the
  ecosystem supports one.
- A clear source layout and a small first working example.
- Contribution instructions and a code of conduct when inviting outside
  contributors.

Never commit API keys, passwords, private data, or credentials. Use environment
variables or the platform's secret store, and provide a safe example
configuration file with placeholder values.

## 4. Make changes verifiable

Use the language ecosystem's standard formatter, linter, tests, and type checker
where applicable. Add focused tests for behavior that matters, especially
input validation, failure cases, data transformations, and critical user flows.

Provide a short, repeatable local verification path, for example:

```text
install dependencies
run formatter/linter
run tests
run the smallest useful build or smoke test
```

Keep the first CI workflow fast and predictable. Run it on pull requests and
updates to the default branch. It should install declared dependencies, run the
same checks developers use locally, and fail clearly when a check fails. Avoid
expensive deployment or large data generation on every pull request.

## 5. Protect the project

- Grant workflows only the permissions they require; prefer read-only defaults.
- Pin or review third-party actions and dependencies according to project risk.
- Enable secret scanning and dependency alerts when available.
- Keep secrets in GitHub Actions secrets or an external secret manager, never in
  workflow files or logs.
- Validate untrusted inputs before using them in shell commands, paths, or APIs.
- Set up branch protection or rulesets for important shared repositories:
  required CI, reviewed changes, and restrictions on force pushes as appropriate.
- Understand the licenses and data-use terms for source material, assets, and
  dependencies; credit sources where required.

## 6. Document how the project changes and ships

Explain how to propose changes, run checks, report bugs, and request features.
For projects with releases, document versioning and release steps, and publish
artifacts with checksums or provenance when useful. Keep generated outputs out
of Git unless the repository has a deliberate reason to version them.

Add issue or pull request templates only when they help collect information the
maintainers actually use. Add labels, milestones, a roadmap, or a changelog as
the collaboration needs become clear; do not make ceremony a prerequisite for
small contributions.

## 7. A practical first-release checklist

- [ ] A new contributor can understand the project's purpose and current status.
- [ ] Setup and the smallest useful example work from a clean checkout.
- [ ] Runtime and dependencies are declared and reproducible.
- [ ] Formatting, tests, and any build checks have a documented command.
- [ ] CI runs the relevant checks for proposed changes.
- [ ] Secrets and local/generated files are excluded from Git.
- [ ] License and third-party data/assets are understood.
- [ ] Failure cases are visible and actionable; the project does not report
  success after silently skipping required work.
- [ ] Repository settings match its audience and risk.
- [ ] A maintainer knows how to release, back up, and hand off the project.

## Skills that make repository setup effective

Repository creation combines several skills; no single framework choice makes a
repository "proper":

1. **Problem framing:** define users, first outcome, constraints, and non-goals.
2. **Technical selection:** choose a supported language, dependencies, and
   architecture proportionate to the problem.
3. **Git and GitHub fluency:** branches, pull requests, reviews, Actions,
   permissions, issues, and releases.
4. **Quality engineering:** testing strategy, automation, useful error handling,
   and reproducible builds.
5. **Security and licensing:** secret handling, dependency hygiene, data privacy,
   and rights to code/content/assets.
6. **Documentation:** write for a new user and a future maintainer.
7. **Operational judgment:** know what to automate, what to keep manual, and how
   to recover or hand over the project.

The right balance depends on the idea. Start with the smallest set of practices
that makes the project understandable, reproducible, and safe; strengthen it as
usage and risk grow.
