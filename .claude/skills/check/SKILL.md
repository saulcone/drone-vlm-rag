---
name: check
description: Run every quality check of drone-vlm-rag (ruff lint, ruff format, strict mypy, pytest with coverage) and summarise the result.
disable-model-invocation: true
---

# /check

If `pyproject.toml` does not exist yet, say that the checks are set up by spec 001 and stop.

Run each check from the repository root, all of them even if one fails:

1. `uv run ruff check .`
2. `uv run ruff format --check .`
3. `uv run mypy`
4. `uv run pytest`

Then print one line per check (`pass` / `fail`) and the coverage of `src/` reported by pytest (spec 000 requires at least 80 %). For each failure, show the relevant error lines and the likely cause.

Do not fix anything unless the author asks. Never commit.
