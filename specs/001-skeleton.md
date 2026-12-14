# 001 · Skeleton

Status: Done
Depends on: 000

## Context

Spec 000 sets quality rules (strict typing, lint, formatting, tests with 80 % coverage, CI in green before merging) and a stack (Python, uv, PostgreSQL with pgvector). Nothing enforces them yet: there is no Python project, no CI and no database. This spec builds the empty project that every later spec plugs into, so that from spec 002 on every task is checked automatically.

## Requirements

- **R1** The project is a uv-managed Python package `drone_vlm_rag` in a `src/` layout, with `requires-python = ">=3.12"`, Python 3.12 pinned in `.python-version` and `uv.lock` committed.
- **R2** Development dependencies only: ruff, mypy, pytest and pytest-cov. No runtime dependencies yet.
- **R3** Ruff lints and formats `src/` and `tests/`, with its configuration in `pyproject.toml`.
- **R4** mypy runs in strict mode over `src/` and `tests/`, with its configuration in `pyproject.toml`, so that `uv run mypy` needs no arguments.
- **R5** `uv run pytest` measures coverage of `src/` and fails below 80 %. An example module and its test show the setup works.
- **R6** `docker-compose.yml` defines one service, `db`: PostgreSQL with pgvector from a pinned image tag, a named volume, a health check, and its port bound to `127.0.0.1` only. Its credentials come from environment variables, with local-only defaults so that `docker compose up` works without a `.env`.
- **R7** `.gitignore` excludes `.env`, `data/`, the virtual environment and tool caches. `.env.example` lists every environment variable the project reads, without values.
- **R8** A GitHub Actions workflow runs on every PR and every push to `main`, with no secrets: one job runs the four checks of spec 000 (R9); another starts the database with Docker Compose and checks that the `vector` extension can be created.
- **R9** `main` is protected: changes go through a PR, and both CI jobs must pass before merging.
- **R10** A short `README.md` says what the project is and how to set it up for development. The README with results is spec 010.

## Acceptance criteria

- **AC1** Given a fresh clone, when `uv sync --locked` is run, then `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy` and `uv run pytest` all pass.
- **AC2** Given the test suite, when a module in `src/` leaves enough lines uncovered to drop total coverage below 80 %, then `uv run pytest` fails. (Checked once by hand with a temporary module; the threshold lives in `pyproject.toml`.)
- **AC3** Given no `.env` file, when `docker compose up -d --wait` is run, then the `db` service is healthy within 60 seconds and `CREATE EXTENSION IF NOT EXISTS vector;` succeeds in it.
- **AC4** Given `docker-compose.yml` and `.env.example`, when a test collects every `${VAR}` used in the compose file, then each one is listed in `.env.example`, and no variable in `.env.example` has a value.
- **AC5** Given the repository, when `git check-ignore .env data/example.pdf` is run, then both paths are ignored.
- **AC6** Given a PR to `main`, when CI runs, then both jobs run and the PR can only be merged when both pass. (The PR of this spec is the evidence.)

## Out of scope

- Database driver, schema and migrations: spec 004.
- A settings module that reads environment variables from Python: the first spec that needs a variable in code.
- A command-line entry point: spec 002 (`fetch`).
- The application's Dockerfile and deployment: spec 010.
- Pre-commit hooks, Dependabot and release tooling: can be proposed later.

## Design

### Files

```
.python-version              # 3.12
pyproject.toml               # project, dev dependencies, ruff, mypy, pytest, coverage
uv.lock
src/drone_vlm_rag/__init__.py
src/drone_vlm_rag/py.typed
tests/test_package.py        # example test
tests/test_env_example.py    # AC4
docker-compose.yml
.env.example
.gitignore
.github/workflows/ci.yml
README.md
```

### Tool configuration (in `pyproject.toml`)

- **Build backend**: `uv_build`, uv's own backend, so no extra tool is involved.
- **Ruff**: line length 100; rules `E`, `W`, `F`, `I` (imports), `B` (bugbear), `UP` (pyupgrade), `SIM` and `RUF`. Formatting with ruff's defaults.
- **mypy**: `strict = true`, `files = ["src", "tests"]`.
- **pytest**: `addopts = "--cov=drone_vlm_rag --cov-report=term-missing --cov-fail-under=80"`, `testpaths = ["tests"]`.

### Example module

`drone_vlm_rag/__init__.py` exposes `__version__`, read from the installed package metadata. `tests/test_package.py` checks that it matches the version in `pyproject.toml`. Simple, but it proves that the package installs, imports and is measured by coverage.

### Database

- Image `pgvector/pgvector` with PostgreSQL 17, pinned to an exact tag at implementation time. PostgreSQL 17 rather than 18, because free managed Postgres plans (spec 010) widely support 17 with pgvector.
- Variables `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` and `POSTGRES_PORT`, with defaults in the compose file (`${POSTGRES_PASSWORD:-postgres}` and so on). The default host port is `55432`, not `5432`: 5432 and 5433 are often taken by a native PostgreSQL install or another project's container, which makes `docker compose up` fail with no `.env`. The defaults are acceptable because the port is bound to `127.0.0.1` and the database only holds public corpus data. Production credentials are spec 010's concern.
- Health check with `pg_isready`. Named volume `pgdata`.
- The extension is not created here: creating it is part of the schema migrations (004). AC3 only checks that it is available.

### CI (`.github/workflows/ci.yml`)

- Triggers: `pull_request` and `push` to `main`.
- Job `checks`: `astral-sh/setup-uv`, `uv sync --locked`, then the four checks as separate steps, so a failure names the check.
- Job `database`: `docker compose up -d --wait`, then `docker compose exec -T db psql -U postgres -c "CREATE EXTENSION IF NOT EXISTS vector;"`, then `docker compose down -v`.
- No secrets, no network calls in tests (spec 000, R10).

### Decisions

- **Python 3.12** rather than a newer version: it is the floor set in spec 000, and most ML libraries (local embedding models, spec 005) publish wheels for it.
- **GitHub Actions**: the repository is on GitHub, and public repositories run it at no cost (spec 000, R11).
- **No runtime dependencies yet**: each one arrives with the spec that needs it (spec 000, R7).
- **Database check in CI instead of a pytest test**: tests stay free of network and Docker (spec 000, R10). The database job covers AC3.

## Tasks

- [x] T1 `pyproject.toml`, `.python-version`, package `drone_vlm_rag` with `__version__` and `py.typed`, `uv.lock`. Test: `tests/test_package.py`.
- [x] T2 Ruff and mypy configuration; all code passes both. Serves AC1.
- [x] T3 pytest and coverage configuration with the 80 % threshold. Check AC2 by hand and note the outcome in `Results`.
- [x] T4 `.gitignore` and `.env.example`. Test: `tests/test_env_example.py` (AC4). Check AC5.
- [x] T5 `docker-compose.yml`. Check AC3 locally.
- [x] T6 `.github/workflows/ci.yml` with the `checks` and `database` jobs.
- [x] T7 `README.md` (setup for development), replacing the UTF-16 placeholder from the first commit with a UTF-8 file, and the setup commands in `CLAUDE.md`.
- [x] T8 Protect `main`: PR required, both CI jobs required (author, AC6).

## Results

Closed on 2026-12-14.

### Delivered

- uv project `drone-vlm-rag` 0.1.0 with the package `drone_vlm_rag` (`__version__`, `py.typed`), Python 3.12 pinned, `uv.lock`, and only dev dependencies: ruff, mypy, pytest, pytest-cov.
- Ruff (line length 100, rules `E W F I B UP SIM RUF`), strict mypy over `src` and `tests`, and pytest with an 80 % coverage threshold on `src/`, all configured in `pyproject.toml`.
- `docker-compose.yml` with one `db` service: `pgvector/pgvector:1.0.0-pg17-trixie`, named volume `pgdata`, `pg_isready` health check, port bound to `127.0.0.1` (default `55432`), credentials from environment variables with local defaults.
- `.gitignore` and `.env.example` (four `POSTGRES_*` variables, no values), with `tests/test_env_example.py` keeping them in sync with the compose file.
- `.github/workflows/ci.yml` with the `checks` and `database` jobs, on every PR and push to `main`, without secrets.
- Ruleset `branch-protection`, active on `main`: PR required (0 approvals), status checks `checks` and `database` required, deletions and force pushes blocked, no bypass actors.
- `README.md` rewritten in UTF-8 with the development setup, and the setup commands in `CLAUDE.md`.

### Evidence per criterion

| Criterion | Evidence |
| --- | --- |
| AC1 | CI job `checks` on PR #3 (runs 49376421693, 49378146310 and 49378452163): fresh checkout, `uv sync --locked`, then the four checks, all passing. Same result locally: 7 tests, 100 % coverage of `src/`. |
| AC2 | Manual check (T3), below. |
| AC3 | Local check (T5), below; CI job `database` passes with no `.env` and `--wait-timeout 60` (whole job: 22 s in run 49378452163). |
| AC4 | `tests/test_env_example.py::test_compose_variables_are_listed_in_env_example` and `::test_env_example_has_no_values`. Both were seen failing when a variable was removed from `.env.example` and when one was given a value. |
| AC5 | `git check-ignore .env data/example.pdf` prints both paths and exits with code 0 (T4), below. |
| AC6 | PR #3: with the ruleset active, its merge state was `BLOCKED` while CI ran on commits `f0f7075` and `f8166bb`, and `CLEAN` once `checks` and `database` passed. |

### Notes recorded during implementation

- **AC2** (checked by hand on 2026-12-14, T3): with a temporary module `src/drone_vlm_rag/_ac2_uncovered.py` of 10 uncovered statements, `uv run pytest` reported "Coverage failure: total of 17 is less than fail-under=80" (total 16.67 %) and exited with code 1. After deleting the module, coverage was back to 100 % and `uv run pytest` exited with code 0.
- **AC3** (checked locally on 2026-12-14, T5): with no `.env`, `docker compose up -d --wait` reported the `db` service healthy 6 s after the command started (image already pulled); `CREATE EXTENSION IF NOT EXISTS vector;` succeeded, with pgvector 1.0.0 on PostgreSQL 17.12. Image pinned to `pgvector/pgvector:1.0.0-pg17-trixie`, the newest exact `pg17` tag on Docker Hub at implementation time.
- **AC5** (checked on 2026-12-14, T4): `git check-ignore -v .env data/example.pdf` matched both paths (`.gitignore` lines 2 and 5) and exited with code 0.
- **CI** (T6): the `database` job runs `docker compose up -d --wait --wait-timeout 60`, so CI enforces AC3's 60-second limit. `astral-sh/setup-uv` publishes no floating major tag, so it is pinned to `v10.4.2`; `actions/checkout` uses `v7`.
- **Default host port 55432** (T5): the first local run failed because port 5432 was already taken by a native PostgreSQL install and another project's container. The spec's Design was updated to make the default `55432`.
