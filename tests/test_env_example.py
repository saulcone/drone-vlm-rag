"""AC4: every variable used in docker-compose.yml is listed in .env.example, without a value."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
COMPOSE = ROOT / "docker-compose.yml"
ENV_EXAMPLE = ROOT / ".env.example"

# `${VAR}`, `${VAR:-default}`, `${VAR-default}`, ... but not `$${VAR}`, which Compose
# passes to the container as a literal `${VAR}`.
COMPOSE_VARIABLE = re.compile(r"(?<!\$)\$\{([A-Za-z_][A-Za-z0-9_]*)")


def compose_variables(text: str) -> set[str]:
    return set(COMPOSE_VARIABLE.findall(text))


def env_example_entries(text: str) -> dict[str, str]:
    entries: dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        name, separator, value = stripped.partition("=")
        assert separator, f"not a NAME=value line in .env.example: {line!r}"
        entries[name.strip()] = value.strip()
    return entries


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("${A}", {"A"}),
        ("${B:-x} ${C-y} ${D:?error}", {"B", "C", "D"}),
        ("pg_isready -U $${ESCAPED}", set()),
        ("$NOT_BRACED and plain text", set()),
    ],
)
def test_compose_variables_parsing(text: str, expected: set[str]) -> None:
    assert compose_variables(text) == expected


def test_compose_variables_are_listed_in_env_example() -> None:
    used = compose_variables(COMPOSE.read_text(encoding="utf-8"))
    listed = env_example_entries(ENV_EXAMPLE.read_text(encoding="utf-8"))

    assert used, "docker-compose.yml uses no ${VAR}: the regex no longer matches"
    assert used <= listed.keys(), f"missing in .env.example: {sorted(used - listed.keys())}"


def test_env_example_has_no_values() -> None:
    listed = env_example_entries(ENV_EXAMPLE.read_text(encoding="utf-8"))

    with_values = sorted(name for name, value in listed.items() if value)
    assert not with_values, f"variables with a value in .env.example: {with_values}"
