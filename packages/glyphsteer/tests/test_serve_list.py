"""The embedding sidecar's one list of requirements (DESIGN.md §11): what the container installs is what the `serve`
extra installs."""
from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]


def test_the_serve_extra_is_the_containers_own_list():
    if not (HERE / "serve" / "requirements.txt").is_file():
        pytest.skip("the sidecar's folder is the repository's, not the wheel's")
    listed = [ln.strip() for ln in (HERE / "serve" / "requirements.txt").read_text(encoding="utf-8").splitlines() if ln.strip()]
    extra = tomllib.loads((HERE / "pyproject.toml").read_text(encoding="utf-8"))["project"]["optional-dependencies"]["serve"]
    assert extra == listed
