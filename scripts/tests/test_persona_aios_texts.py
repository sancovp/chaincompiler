"""Every committed persona AIOS is what its writer writes today, byte for byte (DESIGN.md §7).

`roll_up_algebra` writes a persona AIOS — a folder holding `CLAUDE.md`, `legend.json` and `kb/` — once, when the
system is minted, and re-applying a GBA never writes it again; so a change to `_write_persona_aios` reaches a
committed persona folder only when that folder is written again. Every such folder the git tree holding this
repository tracks is read: the source home's whole tree where ChainCompiler is one of its folders (the writer's folders
in other projects among them), the repository alone in a clone of it. From each `CLAUDE.md` the inputs it was written
from are read back — domain, persona name, blurb, moves, selector or not, the AC, CoR and SC skill names — the folder
is written again from them through `_write_persona_aios` in a scratch folder, and the three files it writes are
compared byte for byte. A folder whose text does not read back to those inputs, or whose files differ from a fresh
write, is named with what to do. The writer writes `legend.json` and names the grade vocabulary only where glyphsteer,
chainaios's optional extra `legend`, is installed, so without it these tests are skipped, naming why."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from chainaios.bandit import _write_persona_aios

pytest.importorskip("glyphsteer", reason="the persona AIOS writer writes legend.json and names the grade vocabulary "
                                          "only with glyphsteer, chainaios's optional extra `legend`")

ROOT = Path(__file__).resolve().parents[2]
HOME = Path(subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                           check=True).stdout.strip())
WRITTEN = ("CLAUDE.md", "legend.json", "kb/README.md")


def persona_aioses(root: Path) -> list[Path]:
    """Every persona AIOS folder the git tree at `root` tracks: a tracked `CLAUDE.md` beside a `legend.json` and a
    `kb/`, with no `gba.json` (a GBA's own folder is written by `_apply_tree`, not by this writer)."""
    listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", "CLAUDE.md", "*/CLAUDE.md"],
                            capture_output=True, text=True, check=True).stdout
    found = []
    for rel in filter(None, listed.split("\0")):
        here = (root / rel).parent
        if (here / "legend.json").is_file() and (here / "kb").is_dir() and not (here / "gba.json").exists():
            found.append(here)
    return sorted(found)


def inputs(text: str):
    """The inputs a persona AIOS's `CLAUDE.md` was written from, read back from it, or None when it holds none."""
    head = re.search(r"^# (.+) — (a bandit chain system|a rolled-up chain system) for `([^`]+)`$", text, re.M)
    if not head:
        return None
    name, kind, domain = head.groups()
    selector = kind == "a bandit chain system"
    who = re.escape("the ChainSelector" if selector else "a chain-of-reasoning persona")
    body = re.search(rf"^You are the \*\*{re.escape(name)}\*\*: {who} \((.+?)\), specialized to the "
                     rf"`{re.escape(domain)}` domain\. (.*)\.$", text, re.M)
    cor = re.search(r"^- \*\*CoR\*\* \([^)]*\): `([^`]+)`$", text, re.M)
    sc = re.search(r"^- \*\*SC\*\* \(the rollup\): `([^`]+)`$", text, re.M)
    if not (body and cor and sc):
        return None
    persona = SimpleNamespace(name=name, blurb=body.group(2),
                              moves=[SimpleNamespace(name=m) for m in body.group(1).split(" → ")])
    ac = [Path(n) / "SKILL.md" for n in re.findall(r"^- \*\*AC\*\* \(how to think\): `([^`]+)`$", text, re.M)]
    return domain, persona, ac, Path(cor.group(1)) / "SKILL.md", Path(sc.group(1)) / "SKILL.md", selector


def stale(root: Path, scratch: Path) -> list[str]:
    """Each persona AIOS under `root` that is not, byte for byte, what its writer writes from its own inputs."""
    out = []
    for i, pdir in enumerate(persona_aioses(root)):
        where = f"{pdir.relative_to(root).as_posix()}/"
        got = inputs((pdir / "CLAUDE.md").read_text(encoding="utf-8"))
        if got is None:
            out.append(f"{where}CLAUDE.md reads back to no persona AIOS's inputs: write the folder again through "
                       "chainaios.bandit._write_persona_aios from the inputs it was rolled up from")
            continue
        domain, persona, ac, cor, sc, selector = got
        fresh = _write_persona_aios(domain, persona, ac, cor, sc, scratch / str(i), selector=selector)
        differ = [f for f in WRITTEN if not (fresh / f).is_file() or not (pdir / f).is_file()
                  or (fresh / f).read_bytes() != (pdir / f).read_bytes()]
        if differ:
            out.append(f"{where} differs from what its writer writes today in {differ}: write it again through "
                       "chainaios.bandit._write_persona_aios from its own inputs")
    return out


def _fresh(tmp: Path) -> Path:
    persona = SimpleNamespace(name="Probe", blurb="a probe", moves=[SimpleNamespace(name=m) for m in ("Ask", "Held")])
    pdir = _write_persona_aios("probe", persona, [Path("probe-pass/SKILL.md")], Path("probe/SKILL.md"),
                               Path("probe-sc/SKILL.md"), tmp, selector=False)
    subprocess.run(["git", "-C", str(tmp), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(tmp), "add", "-A"], check=True)
    return pdir


def test_a_fresh_write_passes_and_every_stale_one_is_named(tmp_path):
    root = tmp_path / "tree"
    pdir = _fresh(root)
    assert stale(root, tmp_path / "s0") == []
    claude = pdir / "CLAUDE.md"
    fresh = claude.read_text(encoding="utf-8")
    plants = {
        "markers gone (a text the template never rendered)": re.sub(r"(?m)^<!-- /?[A-Za-z_]+ -->\n?", "", fresh),
        "every marker kept, the grade file called a legend again": fresh.replace("Grade vocabulary:", "Legend:", 1),
        "no persona AIOS at all": "# notes\n",
    }
    for i, (what, text) in enumerate(plants.items(), 1):
        claude.write_text(text, encoding="utf-8")
        found = stale(root, tmp_path / f"s{i}")
        assert len(found) == 1 and found[0].startswith("probe-probe-persona/"), what
    claude.write_text(fresh, encoding="utf-8")
    (pdir / "kb" / "README.md").write_text("# edited\n", encoding="utf-8")
    assert "['kb/README.md']" in stale(root, tmp_path / "s9")[0]


def test_every_committed_persona_aios_is_what_its_writer_writes(tmp_path):
    aioses = persona_aioses(HOME)
    assert any(p.is_relative_to(ROOT / "personas") for p in aioses), "no persona AIOS found under personas/"
    assert stale(HOME, tmp_path) == []
