# Spec-driven implementation plan for the RAG system

Dec 14, 2026 · @Saúl

The system is built in 11 specs, one per piece, in the order they depend on each other: first the principles, the skeleton, the corpus and the evaluation dataset, and only then ingestion, search and generation. That way every spec has measurable acceptance criteria from the start.

## How we work

Every spec follows the same cycle, on its own branch and with its own PR. The spec is merged before the code, so the design is reviewed on its own.

1. **Write the spec** (author): the problem it solves, requirements, measurable acceptance criteria and what is out of scope. `/spec NNN init` creates it from the template.
2. **Review it** before coding: every criterion must be checkable by a test or a metric. `/spec NNN review`.
3. **Technical plan**: data model, interfaces, decisions and discarded alternatives, inside the same spec. `/spec NNN plan`.
4. **Tasks**: an ordered list of small steps, each with its test.
5. **Implement**: the AI implements against the spec, and the author writes the key parts by hand (chunking, hybrid search, citation validation, metrics). `/spec NNN implement`.
6. **Verify**: tests and evaluation green, criteria marked as met and results recorded in the spec. `/spec NNN verify`.
7. **Close**: PR with green CI, and the spec moves to `Done`. `/spec NNN close`.

If a decision changes during implementation, the spec changes first, then the code. The spec is always the source of truth. The rules for the whole cycle are in `specs/000-principles.md`.

## Structure and template

Specs live in the repository, numbered in implementation order:

```
specs/
├── 000-principles.md
├── 001-skeleton.md
├── 002-corpus.md
├── ...
└── _template.md
corpus/sources.yaml      # corpus manifest
eval/questions.jsonl     # evaluation dataset
eval/results/            # output of every evaluation run
```

Every spec follows `specs/_template.md`: status and dependencies, then `Context`, `Requirements`, `Acceptance criteria`, `Out of scope`, `Design`, `Tasks` and `Results`.

## Spec list

Numeric targets are not invented: spec 005 measures a baseline and the thresholds of later specs are set from it. Every model and service is local or free-tier (0 €/month, spec 000).

| Spec | Delivers | Depends on | Key acceptance criterion |
| --- | --- | --- | --- |
| 000 Principles | Project rules: stack, quality, conventions, zero cost, secrets out of the repo, workflow commands | — | Approved document; Claude Code reads it through `CLAUDE.md` |
| 001 Skeleton | Python project with uv, ruff, mypy, pytest, CI and Postgres with pgvector in Docker Compose | 000 | CI green with an example test; `docker compose up` starts the database |
| 002 Corpus | `sources.yaml` manifest with each source's license and a `fetch` command | 001 | Every entry has a license; the command downloads the full corpus and is repeatable |
| 003 Evaluation dataset | `questions.jsonl` with questions, expected passages and answer; includes unanswerable questions | 002 | At least 40 hand-reviewed questions, 20 % without an answer in the corpus |
| 004 Ingestion | PDF and Markdown loading, cleaning, configurable chunking, database schema and migrations | 002 | Ingesting twice duplicates nothing; the thesis's personal pages are excluded |
| 005 Semantic search | Embeddings (local model), pgvector index and retrieval evaluation (recall@k, MRR) | 003, 004 | Evaluation command that stores results; recall@5 baseline measured |
| 006 Hybrid search | Full-text search fused with semantic search | 005 | Recall@5 improves over the baseline, or the reason is documented |
| 007 Generation with citations | Prompt, structured output, citation validation, "I don't know", configurable provider (Ollama locally, free tier in the demo) | 006 | Every answer cites retrieved passages; unanswerable questions get "I don't know"; tests with the mocked model |
| 008 API | FastAPI: ask, list documents and status; consistent errors; per-IP rate limit and cache | 007 | API tests green; exceeding the limit returns 429 |
| 009 Demo page | Question, answer, linked sources, example questions and loading state | 008 | Usable end to end without errors on mobile and desktop |
| 010 Production | Dockerfile, deployment on free tiers, logging, degraded mode and README with results | 009 | Public demo running; degraded mode (retrieval only) is triggered when the free quota runs out |

## Milestones

| Milestone | Specs | What can be shown |
| --- | --- | --- |
| 1. Measurable base | 000–005 | Ingested corpus, evaluation dataset and a retrieval baseline with numbers |
| 2. Reliable answers | 006–007 | Answers with citations and "I don't know", with the hybrid search improvement measured |
| 3. Public demo (version 1) | 008–010 | Link on the CV: working page, zero cost and README with results |
| 4. Version 2 (optional) | New specs | Reranking, streaming answers, document upload with authentication and ingestion of the thesis code |

When milestone 1 is closed there is already something to talk about in an interview, even before the demo is published.

## Open decisions

These decisions are closed within the spec indicated, not before starting:

- [ ] **Corpus licenses** (002): review each arXiv paper and confirm whether the thesis can be published (RUA, supervisors).
- [ ] **Embeddings model** (005): small local model, chosen according to the server's memory. Paid APIs are excluded (000).
- [ ] **Generation model** (007, 010): Ollama locally; for the demo, a provider with a free tier and no payment method attached. Budget closed in 000: 0 €/month.
- [ ] **Deployment** (010): where the API, the pgvector database and the page go, after reviewing each free plan's limits.
- [x] **Project and repository name** (000): `drone-vlm-rag`.
