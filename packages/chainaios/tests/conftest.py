"""Every test here stands in a temporary folder of its own and can start no agent outside pytest's own: one that would is
refused before anything starts, its launcher named, in the programs a test starts too."""
import pytest


@pytest.fixture(autouse=True)
def only_agents_of_its_own(tmp_path, tmp_path_factory, monkeypatch):
    monkeypatch.setenv("CHAINCOMPILER_AGENTS_UNDER", str(tmp_path_factory.getbasetemp()))
    monkeypatch.chdir(tmp_path)
