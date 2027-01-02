"""Every command says its version where its code lies and no package is installed, as the plugin runs them (DESIGN.md §16)."""
import importlib
import importlib.metadata

from click.testing import CliRunner
import pytest


@pytest.mark.parametrize("module", ["accc", "corcc", "sccc", "honeyc", "dietc", "chainaios", "personacc", "ccmarket"])
def test_it_says_its_version_though_nothing_is_installed(module, monkeypatch):
    def nothing(name, *_):
        raise importlib.metadata.PackageNotFoundError(name)
    monkeypatch.setattr(importlib.metadata, "version", nothing)
    monkeypatch.setattr(importlib.metadata, "packages_distributions", dict, raising=False)
    said = CliRunner().invoke(importlib.import_module(f"{module}.cli").main, ["--version"])
    assert said.exit_code == 0 and importlib.import_module(module).__version__ in said.output, said.output or repr(said.exception)
