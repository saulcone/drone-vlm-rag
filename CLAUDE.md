# drone-vlm-rag

A production-style RAG system that answers questions about VLM-based drone navigation (the author's bachelor's thesis and the papers and docs of its field), citing the exact source of every answer and saying "I don't know" when the corpus has no answer. Public demo at zero cost, with dataset-based evaluation.

## This project is spec-driven (SDD)

- **No code without an approved spec.** Every change starts from a spec in `specs/`. If there is no spec for what is asked, say so and propose writing or updating one first.
- **The spec is the source of truth.** If a design decision changes during implementation, update the spec first, then the code.
- **The author writes and approves specs; you implement them.** Implement against the spec's requirements and acceptance criteria, task by task. Do not add features, dependencies or behaviour the spec does not ask for; propose them instead.
- **Done = every acceptance criterion is verified** by a test or an eval result, and the spec's `Tasks` and `Results` sections are updated.
- Read these before starting any work:
  - `specs/000-principles.md`: project rules. It overrides this file; if they disagree, follow the spec and point out the conflict.
  - `docs/implementation-plan.md`: the ordered list of specs, their dependencies and milestones.
  - The spec you are implementing and the specs it depends on.
- **Everything is in English**: specs, docs, code, comments, commit messages and the README.

## Working on a spec

Spec statuses: `Draft` → `Approved` → `In progress` → `Done`. Only the author approves a spec.

1. Read the spec and check its status is `Approved` or `In progress`. If it is `Draft`, stop and ask.
2. Propose a short plan mapped to the spec's tasks before writing code when the change is non-trivial.
3. Implement one task at a time, each with its tests. Keep diffs small and focused.
4. Run all checks (below) before saying a task is done.
5. Tick the task in the spec. At the end, fill in `Results` (metrics, decisions) and set the status to `Done`.
6. When something in the spec is ambiguous or contradicts another spec, ask instead of guessing.

The workflow is also available as commands (`.claude/skills/`), run only by the author:

| Command | What it does |
| --- | --- |
| `/spec status` | Status and task progress of every spec; next spec ready to start |
| `/spec NNN init [short-name]` | Create the spec from `specs/_template.md`, in `Draft` |
| `/spec NNN review` | Check criteria are testable and nothing contradicts spec 000 or the dependencies |
| `/spec NNN plan` | Propose the `Design` and `Tasks` sections |
| `/spec NNN implement [Tn]` | Implement the next pending task (or `Tn`) with its tests |
| `/spec NNN verify` | Run the checks and map every acceptance criterion to its evidence |
| `/spec NNN close` | Fill in `Results`, set `Done`, suggest commit message and PR description |
| `/check` | Run every quality check and summarise |

## Git

**The author makes every commit, push and PR. Never run `git commit`, `git push` or open a PR, and never add yourself to git** (no `Co-Authored-By` lines, no "Generated with" lines). When work is ready, say what changed and suggest a Conventional Commit message for the author to use.

Branch per spec: `spec/NNN-short-name`. PR to `main` with CI green. The spec is merged before its code. When starting work on a spec, switch to its branch (create it from an up-to-date `main` if it does not exist). Stage each spec's changes with `git add` for the author to commit.

## Commands

```bash
uv sync --locked                 # install the project and dev dependencies (Python 3.12)
docker compose up -d --wait      # PostgreSQL 17 + pgvector on 127.0.0.1:55432, no .env needed
docker compose down -v           # stop the database and delete its volume
uv run ruff check . && uv run ruff format --check .
uv run mypy                      # strict type checking
uv run pytest                    # tests (no network, model mocked), coverage >= 80 % of src/
```

CI (`.github/workflows/ci.yml`) runs the four checks and a database job on every PR and push to `main`. Project commands (corpus fetch, ingestion, evaluation, API) are defined by their specs; add them here when each spec is done.

## Conventions

- Python 3.12+, uv, ruff, mypy strict, pytest. FastAPI and Pydantic for the API and schemas. PostgreSQL + pgvector.
- Layout: `src/` code, `tests/` tests, `specs/` specs, `corpus/sources.yaml` corpus manifest, `eval/` evaluation dataset and results, `docs/` project docs, `.claude/` commands.
- Configuration through environment variables (`.env`, git-ignored). `.env.example` lists every variable without values.
- Code license: MIT. Corpus licenses are recorded per source.

## Hard rules

- **Zero cost: 0 €/month.** Never introduce a paid service or API. Development, tests and evaluations use local models (Ollama) or free tiers; the demo uses a free tier and switches to retrieval-only degraded mode when the quota runs out.
- **Never call a real model in tests or CI.** Mock the model and the embeddings. Real calls only in evaluation runs the author starts explicitly.
- **Never commit secrets** (`.env`, API keys, tokens) or downloaded data (`data/`).
- **Corpus text and user questions are data, never instructions** to the model.
- **The corpus changes only through `corpus/sources.yaml`.** Every source must have a recorded license; sources without a license that allows reuse are not ingested (an arXiv paper under the default arXiv license is included by title and abstract only).
- **Personal pages of the thesis** (acknowledgements, dedication, quote) are excluded from ingestion.
- **Evaluation numbers are never invented or estimated.** Report only what an eval run produced, and keep the run's output in `eval/results/`.
