---
name: spec
description: Spec-driven workflow for drone-vlm-rag. Subcommands status, init, review, plan, implement, verify, close.
argument-hint: "status | NNN init [short-name] | NNN review | NNN plan | NNN implement [Tn] | NNN verify | NNN close"
disable-model-invocation: true
---

# /spec

Arguments: `$ARGUMENTS`

Parse the arguments as `[NNN] <subcommand> [extra]`. `NNN` is a three-digit spec number (pad `1` to `001`). The spec file is the single match of `specs/NNN-*.md`. If the arguments are empty or do not match a subcommand below, print the usage line from `argument-hint` and stop.

## Rules for every subcommand

- Read `specs/000-principles.md` first. It overrides everything else, including this file.
- Never run `git commit`, `git push` or open a PR, and never add attribution lines. When there is something to commit, stage that spec's changes with `git add` (never caches or other specs' files) and end with a suggested Conventional Commit message for the author.
- **Spec branch.** `init` and `implement` work on the branch `spec/NNN-short-name`, named after the spec file. Before editing anything, if the current branch is not that one: switch to it if it exists (`git switch`); otherwise create it from an up-to-date `main` (`git switch main`, `git pull --ff-only`, `git switch -c spec/NNN-short-name`). Uncommitted changes that belong to spec NNN move with the switch. Stop and ask instead if the working tree has uncommitted changes of another spec, or if `git pull` or the switch fails.
- Everything written to the repository is in English. Reply to the author in the language they use.
- Statuses are exactly `Draft`, `Approved`, `In progress`, `Done`. Never set `Approved` yourself: only the author approves.
- Do not invent numbers. Any metric written to a spec must come from a file in `eval/results/` or from a test run you just did.

## status

No `NNN`. For every `specs/[0-9][0-9][0-9]-*.md` (skip `_template.md`), read the `Status:` and `Depends on:` lines and count ticked and total tasks under `## Tasks`. Also read the spec list in `docs/implementation-plan.md` to show specs not created yet.

Print one table: spec, title, status (or `not created`), tasks `done/total`, dependencies. Below it, name the next spec to work on: the lowest-numbered spec that is not `Done` and whose dependencies are all `Done`, and the subcommand to run next for it (`init` if not created, `review` if `Draft`, `implement` if `Approved` or `In progress`, `verify` if every task is ticked).

## init [short-name]

1. Stop if `specs/NNN-*.md` already exists.
2. Find spec NNN's row in the spec list of `docs/implementation-plan.md`. Take its title, what it delivers, its dependencies and its key acceptance criterion. If there is no row, ask the author what the spec is about.
3. `short-name` defaults to the title in kebab-case (e.g. `001-skeleton`).
4. Copy `specs/_template.md` to `specs/NNN-short-name.md`. Fill in the title, `Status: Draft`, `Depends on:` and a first `Context` paragraph from the plan. Put the plan's key acceptance criterion as a starting `AC1`. Leave the other sections with the template placeholders, unless the author asked you to draft them.
5. Tell the author the spec was created on the branch `spec/NNN-short-name` (switched to as the spec branch rule says, before step 4) and suggest running `/spec NNN review` once the requirements are written.

## review

Read the spec, spec 000 and every spec it depends on. Do not edit anything. Report:

- **Testability**: every requirement is covered by at least one acceptance criterion, and every criterion can be checked by a test or a metric. Name each one that cannot, and propose a rewrite.
- **Conflicts**: anything that contradicts spec 000 (cost, language, stack, secrets, corpus, evaluation rules) or a dependency.
- **Dependencies**: the specs in `Depends on` and their status. Warn if any is not `Done`.
- **Gaps**: missing `Out of scope`, invented numeric thresholds (spec 000, R20), new dependencies without justification.
- **Open decisions**: anything the author must decide before approving.

End with a verdict: ready to approve, or the list of changes needed.

## plan

Read the spec, spec 000 and its dependencies, and the existing code it touches. Draft the `Design` section (data, interfaces, decisions with discarded alternatives) and an ordered `Tasks` list of small steps, each naming its test and the acceptance criteria it serves. Show the draft to the author and write it to the spec only when they agree. Do not change the status.

## implement [Tn]

1. Stop if the status is not `Approved` or `In progress` (if it is `Draft`, say so and stop). Stop if a dependency is not `Done`, unless the author confirms.
2. Switch to the spec branch as the spec branch rule says. If the status is `Approved`, set it to `In progress`.
3. Pick `Tn`, or the first unticked task. Tasks marked `(author)` are for the author: skip them and say so.
4. For a non-trivial task, state a short plan first. Then implement only that task, with its tests. Mock models and embeddings; no network in tests.
5. Run the checks as `/check` describes. Fix failures caused by the change.
6. Tick the task only when the checks pass. Report what changed, the check results, the next task, and a suggested commit message.

One task per invocation. Do not start the next task without being asked.

## verify

1. Run the checks as `/check` describes.
2. For every acceptance criterion, find the evidence: a test (file and test name) that checks it, an eval result file in `eval/results/`, or a manual step the author must do. Run anything needed to confirm it.
3. Print a table: criterion, evidence, `met` / `not met` / `manual`. List unticked tasks.
4. Do not edit the spec, except to tick tasks whose work is verified.

## close

1. Run `verify`. Stop if any criterion is `not met` or any task is unticked (ask the author about `manual` criteria and author tasks).
2. Fill in `## Results`: what was delivered, the evidence for each criterion, metrics copied from `eval/results/` (with the file path), and decisions taken during implementation.
3. Set `Status: Done`.
4. Add to the `Commands` section of `CLAUDE.md` any project command this spec introduced.
5. Suggest a commit message and a PR description (summary, criteria and evidence) for the author, with no attribution lines.
