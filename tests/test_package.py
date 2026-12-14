import tomllib
from pathlib import Path

import drone_vlm_rag

PYPROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"


def test_version_matches_pyproject() -> None:
    with PYPROJECT.open("rb") as f:
        expected = tomllib.load(f)["project"]["version"]

    assert drone_vlm_rag.__version__ == expected
