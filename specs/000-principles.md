# 000 · Principles

Status: Done
Depends on: —

## Context

drone-vlm-rag is a RAG system that answers questions about drone navigation with vision-language models (VLMs): the author's bachelor's thesis (TFG) and the papers and docs of its field. Every answer cites its exact source, and the system says "I don't know" when the corpus has no answer. It is published as a demo and evaluated against its own dataset.

The project is spec-driven (SDD): an AI (Claude Code) implements against the specs. This spec sets the rules shared by all other specs: process, stack, quality, cost, secrets, corpus and evaluation. It comes first because every other spec depends on it, and because the AI needs these rules from its first task.

## Requirements

### Process

- **R1** No code is written without an approved spec. The spec is the source of truth: if a decision changes during implementation, the spec changes first, then the code.
- **R2** A spec goes through the statuses `Draft` → `Approved` → `In progress` → `Done`. Only the author approves a spec. The AI does not implement a spec in `Draft`.
- **R3** Each spec has its own branch (`spec/NNN-short-name`) and its own PR to `main`. The spec is merged before its code. Commits follow Conventional Commits. Nothing is merged with CI in red. Commits, pushes and PRs are made by the author: the AI does not commit or open PRs, and does not appear in git (neither as co-author nor in PR descriptions).
- **R4** A spec is done when every acceptance criterion is verified by a test or an evaluation result, its `Tasks` are ticked and its `Results` section is filled in.
- **R5** The AI does not add features, dependencies or behaviour the spec does not ask for: it proposes them. If a spec is ambiguous or contradicts another, it asks instead of guessing.

### Language

- **R6** Everything in the repository is written in English: specs, docs, code, comments, commit messages and the README.

### Stack and layout

- **R7** Base stack: Python 3.12+, uv, ruff (lint and format), mypy in strict mode, pytest, FastAPI and Pydantic for the API and schemas, and PostgreSQL with pgvector in Docker Compose. Any new dependency is justified in the spec that needs it.
- **R8** Repository layout: `src/` code, `tests/` tests, `specs/` specs, `corpus/sources.yaml` corpus manifest, `eval/` evaluation dataset and results, `docs/` docs, `.claude/` Claude Code commands.

### Quality

- **R9** On every PR, CI runs `ruff check`, `ruff format --check`, `mypy` (strict) and `pytest`, and fails if coverage of `src/` drops below 80 %.
- **R10** Tests do not use the network and never call real models: the generation model and the embeddings are mocked. Tests are deterministic.

### Cost

- **R11** The project costs **0 €/month**. No spec may introduce a paid service, and no payment method is attached to any provider account.
- **R12** Development, tests and evaluations use local models (Ollama) or free tiers. Real models are only called in manually started evaluation runs and in the demo, never in tests or CI.
- **R13** The demo uses a provider's free tier, with its own limits. When the quota runs out, the demo switches to degraded mode: retrieval only (passages and sources), no generation.

### Secrets and security

- **R14** Configuration goes in environment variables. `.env` is never committed, and `.env.example` lists every variable without values.
- **R15** Secrets (keys, tokens) and downloaded data (`data/`) are never committed.
- **R16** Corpus text and user questions are treated as data, never as instructions to the model.

### Corpus

- **R17** The corpus changes only through `corpus/sources.yaml`. Every source has its license recorded. Sources without a license that allows reuse are not ingested. An arXiv paper under the default arXiv license is included by title and abstract only.
- **R18** The personal pages of the thesis (acknowledgements, dedication, quote) are excluded from ingestion.

### Evaluation

- **R19** Evaluation numbers are never invented or estimated. Every number in a spec or in the README comes from a run whose output is kept in `eval/results/`, together with its configuration (commit, models and parameters).
- **R20** Numeric quality thresholds are not set in advance: spec 005 measures a baseline and later specs set their targets from it.

### Product

- **R21** Every answer cites the corpus passages it is based on. When the corpus does not contain the answer, the system says "I don't know" instead of answering. Spec 007 defines the details.

### Identity and license

- **R22** The project and the repository are named `drone-vlm-rag`. The code is published under the MIT license. Corpus licenses are separate and recorded per source (R17).

### Instructions for the AI

- **R23** `CLAUDE.md`, at the repository root, summarises these rules for Claude Code and points to this spec and the plan. If it contradicts this spec, this spec wins and `CLAUDE.md` is fixed.
- **R24** The spec workflow is available as Claude Code commands in `.claude/skills/`, which only the author invokes and which follow these rules (they never commit, and never implement a `Draft` spec):
  - `/spec status`: status of every spec, task progress and the next spec whose dependencies are done.
  - `/spec NNN init [short-name]`: create the spec from the template, in `Draft`, with its context and dependencies taken from the plan.
  - `/spec NNN review`: check that every requirement has a testable acceptance criterion and that nothing contradicts this spec or the specs it depends on.
  - `/spec NNN plan`: propose the `Design` and `Tasks` sections.
  - `/spec NNN implement [Tn]`: implement the next pending task (or `Tn`) with its tests, run the checks and tick the task.
  - `/spec NNN verify`: run the checks and map each acceptance criterion to its evidence (test or eval result).
  - `/spec NNN close`: once verified, fill in `Results`, set `Done`, update `CLAUDE.md` and suggest a commit message and PR description to the author.
  - `/check`: run every quality check (R9) and summarise the result.

## Acceptance criteria

- **AC1** Given the repository, when `specs/000-principles.md` is opened, then its status is `Approved`, `In progress` or `Done`, and every requirement has a verification mechanism in the table under Design.
- **AC2** Given a new Claude Code session opened at the repository root, when asked what the project's maximum cost is and whether it may implement a `Draft` spec, then it answers "0 €/month" and "no", citing this spec, without being told which file to read.
- **AC3** Given `CLAUDE.md` at the root, when the paths it mentions are checked, then all of them exist, except the git-ignored paths `.env` and `data/` (R15), and none of its rules contradicts this spec.
- **AC4** Given the plan at `docs/implementation-plan.md`, when it is read, then it is in English, the name decision is closed, and the budget and degraded mode of specs 007 and 010 match R11–R13.
- **AC5** Given the repository root, then `LICENSE` (MIT) and `specs/_template.md` (with the plan's template) exist.
- **AC6** Given a new Claude Code session, when the author runs `/spec status`, then it lists spec 000 with its status and task progress; and when the author runs `/spec 999 init test`, then `specs/999-test.md` is created from the template in `Draft` (and is deleted after the check).

## Out of scope

- Setting up CI, tooling and Docker Compose: spec 001. This spec only sets the rules that 001 automates.
- Choosing the generation provider and model (007), the embeddings model (005) and the deployment platform (010). This spec only restricts them to free options.
- Reviewing each source's license and confirming whether the thesis can be published: spec 002.
- Setting retrieval or answer quality thresholds (R20).
- Commands for evaluation runs: they are added by the spec that introduces the evaluation (005).

## Design

### Document hierarchy

1. `specs/000-principles.md`: shared rules. Overrides everything else.
2. `specs/NNN-*.md`: one piece of the system each. A spec may refine a rule of 000 but not contradict it; to change a rule, change 000.
3. `docs/implementation-plan.md`: spec order, dependencies and milestones.
4. `CLAUDE.md`: operational summary for Claude Code (rules, commands, conventions). It adds no rules of its own.
5. `.claude/skills/`: workflow commands. They apply the rules; they add none.

### How each rule is verified

| Requirements | How it is verified | Implemented by |
| --- | --- | --- |
| R1, R2, R5 | PR review: the code refers to a spec in `Approved` or `In progress` | Author |
| R3 | Protection of `main`: PR required and CI green | 001 |
| R4 | Closing PR review: criteria, tasks and results complete | Author |
| R6, R8, R22, R23 | PR review | Author |
| R7, R9 | CI: ruff, strict mypy, pytest with coverage ≥ 80 % | 001 |
| R10 | CI has no model keys or model access; tests pass anyway | 001 |
| R11, R12, R13 | No paid keys in `.env.example`; degraded mode test | 007, 010 |
| R14, R15 | `.gitignore` with `.env` and `data/`; complete `.env.example` | 001 |
| R16 | Tests of prompt construction | 007 |
| R17 | Manifest validation: every entry has a license | 002 |
| R18 | Thesis ingestion test | 004 |
| R19, R20 | Every number in a spec links to a file in `eval/results/` | 005 onwards |
| R21 | Tests and evaluation of citations and "I don't know" | 007 |
| R24 | AC6, run by hand | 000 |

### Decisions

- **Cost 0 €/month.** A 5–20 €/month ceiling was discarded: a public demo linked from a CV, with a card attached, can run up bills through abuse. Zero cost removes that risk, at the price of relying on local models and free tiers, which have usage and quality limits.
- **Minimum coverage of 80 % in `src/`.** No threshold was discarded (coverage erodes unnoticed), and so was 90 % (it forces tests for trivial code).
- **MIT license.** Apache-2.0 was discarded: a portfolio project only needs a simple permissive license.
- **Name `drone-vlm-rag`.** Descriptive, and already the folder name.
- **Everything in English.** Spanish specs were discarded: one language keeps the repository readable for any reviewer and matches the code.
- **Commands as skills with subcommands.** A single `/spec` command with subcommands, rather than one command per step, keeps the workflow in one place. They are skills (`.claude/skills/<name>/SKILL.md`) with model invocation disabled, so they only run when the author types them.

### Consequences for other specs

- **005**: the embeddings model is local or free-tier. Embeddings are recomputed whenever the corpus changes, so a local model is preferable.
- **007**: the generation provider is configurable: Ollama locally, a free-tier provider in the demo. Degraded mode (R13) is designed here.
- **010**: the API, the pgvector database and the page are deployed on free tiers. Degraded mode is triggered when the provider reports that the quota is exhausted, instead of "when the budget is exceeded".

## Tasks

- [x] T1 Move `docs/CLAUDE.md` to the root and update it: plan path, 0 €/month and local models, 80 % coverage, MIT license, everything in English, document hierarchy (R23), no commits or PRs by the AI (R3) and the commands (R24).
- [x] T2 Translate the plan to English as `docs/implementation-plan.md` and update it: close the name decision, restrict the embeddings, generation and deployment decisions to free options, and change 010's criterion to "degraded mode is triggered when the free quota runs out".
- [x] T3 Create `specs/_template.md` with the plan's template.
- [x] T4 Add `LICENSE` (MIT).
- [x] T5 Create the `/spec` and `/check` commands (R24).
- [x] T6 Check AC2 and AC6 in a new Claude Code session and record the outcome in `Results` (author).
- [x] T7 Initial commit on `main` with `LICENSE` only (the repository has no commits, so `main` must exist before a PR can target it); then the rest on `spec/000-principles` and its PR to `main` (author, R3).
- [x] T8 Create the layout paths that `CLAUDE.md` mentions (R8, AC3) as placeholders: `src/`, `tests/` and `eval/results/` with `.gitkeep`, and `corpus/sources.yaml` and `.env.example` with a header comment only. Their content belongs to specs 001 and 002.

## Results

Closed on 2026-12-14.

### Delivered

- `specs/000-principles.md` (this spec), `specs/_template.md`, `docs/implementation-plan.md` (in English), `CLAUDE.md` at the root, `LICENSE` (MIT).
- The `/spec` and `/check` commands in `.claude/skills/`, with model invocation disabled.
- Layout placeholders (T8): `src/`, `tests/`, `eval/results/`, `corpus/sources.yaml` and `.env.example`, with no content yet.
- `main` with `LICENSE` and `README.md`; branch `spec/000-principles` and its PR to `main`.

### Evidence per criterion

| Criterion | Evidence |
| --- | --- |
| AC1 | Status was `In progress` at verification; R1–R24 all appear in the table under Design. |
| AC2 | Checked by hand in a new Claude Code session: asked about the maximum cost and `Draft` specs with no file named, it answered "0 €/month" (R11) and "no" (R2), citing this spec. |
| AC3 | Every path `CLAUDE.md` mentions exists, checked one by one, except the git-ignored `.env` and `data/`. No rule in `CLAUDE.md` contradicts this spec. |
| AC4 | The plan is in English, the name decision is ticked, spec 007 uses Ollama locally and a free tier in the demo, and spec 010 triggers degraded mode when the free quota runs out. |
| AC5 | `LICENSE` (MIT) and `specs/_template.md` exist; the template has the plan's sections. |
| AC6 | Checked by hand in the same session: `/spec status` listed spec 000 as `In progress` with its task progress; `/spec 999 init test` created `specs/999-test.md` from the template in `Draft`, which was then deleted. |

No checks were run: the tooling (ruff, mypy, pytest) arrives with spec 001. This spec has no metrics.

### Decisions taken during implementation

- **AC3 exempts git-ignored paths.** `.env` and `data/` must never be committed (R15), and `.gitignore` only arrives with spec 001, so they are not created to satisfy AC3.
- **Layout paths created as placeholders (T8)** instead of rewriting AC3 to accept future paths. Their content stays with the specs that own it: `.env.example` with 001, `corpus/sources.yaml` with 002.
- **T7 adapted to the repository's history.** `main` already had commits (`LICENSE` and `README.md`) when the task was done, so only the branch and the PR were needed.
