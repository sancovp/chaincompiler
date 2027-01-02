"""Every file of an agent's folder is found through one class, `chainaios.aios.Folder` (`DESIGN.md` §8): a second finder is a second
answer to what the folder brings."""
import ast
import json
import os
from pathlib import Path

import chainaios
import pytest
from chainaios import Refused, slot
from chainaios.aios import Aios, Folder
from chainaios.cog import COG
from chainaios.gba import GBA
from chainaios.hba import HBA

SOURCE = Path(chainaios.__file__).parent
FINDERS = {"walk", "rglob", "glob", "iterdir", "scandir", "listdir", "fwalk", "files_below"}
OF_AN_AGENT = (".claude", "CLAUDE.md", ".mcp.json", ".claude-plugin")


def PLACED(node) -> list:
    """The parts a path is put together from, where `node` puts one together: `a / b`, `a + b`, an f-string, or what a call is given that makes or asks for a path."""
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Div, ast.Add)):
        return [node.left, node.right]
    if isinstance(node, ast.JoinedStr) and len(node.values) > 1:
        return [ast.Constant("".join(part.value if isinstance(part, ast.Constant) else "{}" for part in node.values))]     # `<name>.mcp.json` lies beside an agent
    called = node.func.attr if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) else getattr(getattr(node, "func", None), "id", "")
    return node.args if called in ("join", "Path", "PurePath", "joinpath", "exists", "isfile", "isdir", "is_file", "is_dir", "open") and len(getattr(node, "args", [])) > 0 else []


# what is listed elsewhere, by the function that does it, and is no finding of what an agent's folder holds
ELSEWHERE = {
    "cli.py": {"gba_new": "the rules a person names, a folder of theirs", "parts_cmd": "whether a place to write in is empty"},
    "detectors.py": {"_lines": "the chains of one syntax", "detect": "the chains of one syntax", "check": "the chains of one syntax"},
    "gba.py": {"_edited_pages": "a scratch folder this function wrote", "_take_away": "whether a folder it emptied is empty",
               "leaves_nothing": "what a make that failed left", "back": "whether a source's folder is empty",
               "give_skill": "the folder of a skill a person gives"},
    "si.py": {"_made_compilers": "the folder the caller works in, which is no agent's", "_files": "a scratch folder it wrote", "_whole": "whether a folder it emptied is empty"},
    "things.py": {"_sc": "the skills beside the caller, named to him in a refusal"},
    "slot.py": {"state": "the transcripts beside an agent, by name"},
}


def finders(text: str) -> set[tuple[str, str]]:
    """Each `(function, what it calls)` in a module's text that lists a folder, or names a `.claude` or a `CLAUDE.md` below one."""
    found = set()

    def look(node, at):
        for child in ast.iter_child_nodes(node):
            here = child.name if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) else at
            if isinstance(child, ast.Call):
                called = child.func.attr if isinstance(child.func, ast.Attribute) else getattr(child.func, "id", "")
                if called in FINDERS:
                    found.add((here, called))
            named = [part.value for part in PLACED(child) if isinstance(part, ast.Constant) and isinstance(part.value, str)]
            found.update((here, f"/ {place}") for text in named for place in text.split("/") if place in OF_AN_AGENT)
            look(child, here)
    look(ast.parse(text), "the module")
    return found


# the person's own Claude Code folder, and the places above an agent that its session is kept from: no agent's folder
PERSONS = {("record.py", "record_path"), ("slot.py", "config_dir"), ("slot.py", "excludes_above"), ("slot.py", "find_binding")}


def test_no_module_finds_the_files_of_an_agents_folder_round_the_class():
    round_it = []
    for module in sorted(SOURCE.glob("*.py")):
        if module.name == "aios.py":
            continue
        for where, what in sorted(finders(module.read_text(encoding="utf-8"))):
            if where not in ELSEWHERE.get(module.name, {}) and not (what.startswith("/ ") and (module.name, where) in PERSONS):
                round_it.append(f"{module.name} {where}: {what}")
    assert round_it == [], "ask chainaios.aios.Folder for it"


def test_a_finder_written_round_the_class_is_seen():
    text = "import os\ndef brings(folder):\n    return [p for p in os.walk(folder)], (folder / '.claude' / 'settings.json')\n"
    assert finders(text) == {("brings", "walk"), ("brings", "/ .claude")}
    for call in ("os.path.join(folder, '.claude')", "Path(folder, '.claude', 'settings.json')", "folder.joinpath('CLAUDE.md')", "Path(f'{folder}/.claude/skills')",
                 "os.path.isfile(folder + '/.claude/settings.json')", "(folder / '.claude/skills').exists()", "folder / '.mcp.json'", "folder / '.claude-plugin'"):
        assert finders(f"def brings(folder):\n    return {call}\n"), call


def test_what_is_listed_elsewhere_is_still_there():
    for module, functions in ELSEWHERE.items():
        assert {where for where, _ in finders((SOURCE / module).read_text(encoding="utf-8"))} >= functions.keys(), module


def test_every_agent_shape_is_the_one_folder():
    assert all(issubclass(shape, Folder) for shape in (Aios, GBA, HBA, COG))
    for shape in (GBA, HBA, COG):
        assert not {"claude_md", "skills_root", "rules_dir", "agents_dir"} & vars(shape).keys(), "said once, by the class"


def test_what_claude_code_takes_is_found_where_an_aioss_own_walk_does_not_go(tmp_path):
    """The two reaches differ on purpose: an AIOS made inside is not this one's, and Claude Code reads its `.claude` all the same."""
    from chainaios.aios import SKIP
    inside = tmp_path / "work" / "other"
    (inside / ".claude").mkdir(parents=True)
    (inside / "aios.json").write_text("{}")
    (tmp_path / "node_modules" / "p" / ".claude").mkdir(parents=True)
    (tmp_path / "plug" / ".claude-plugin").mkdir(parents=True)
    assert dict(Folder(tmp_path).devdirs(SKIP)) == {inside: {".claude"}, tmp_path / "plug": {".claude-plugin"}}
    assert tmp_path / "node_modules" / "p" in dict(Folder(tmp_path).devdirs()), "with no folder to skip, everywhere"


def test_a_folder_linked_to_itself_is_listed_once(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "one.md").write_text("x")
    (tmp_path / "a" / "again").symlink_to(tmp_path / "a")
    assert [f"{at.name}/{f}" for at, files in Folder(tmp_path / "a").every_file() for f in files] == ["a/one.md"]


HOOKED = json.dumps({"name": "p", "hooks": {"Stop": []}})


def page(at: Path, head: str = "") -> Path:
    at.parent.mkdir(parents=True, exist_ok=True)
    at.write_text(f"---\nname: a\ndescription: d\n{head}---\nwords\n")
    return at


@pytest.fixture
def agent(tmp_path):
    folder = tmp_path / "place" / "agent"
    (folder / ".claude").mkdir(parents=True)
    return folder


@pytest.mark.parametrize("name", [".claude-plugin", ".Claude-Plugin", ".CLAUDE-PLUGIN"])
@pytest.mark.parametrize("where", ["", "part/p"])
def test_a_plugin_is_told_whatever_the_capitals_of_its_folder(agent, name, where):
    at = agent / where / name
    at.mkdir(parents=True)
    (at / "plugin.json").write_text(HOOKED)
    assert [n.lower() for n in slot.own_settings(agent)] == [f"{where}/.claude-plugin/plugin.json".lstrip("/")]
    assert [n.lower() for n in slot._hooks_there(agent)] == [f"{where}/.claude-plugin/plugin.json".lstrip("/")]


def test_a_plugin_under_claude_is_one_whatever_its_capitals(agent):
    at = agent / ".claude" / "skills" / "p" / ".Claude-Plugin"
    at.mkdir(parents=True)
    (at / "plugin.json").write_text(HOOKED)
    page(at.parent / "SKILL.md")
    assert slot.own_settings(agent)[".claude/skills/p"] == ["a plugin"]


def test_settings_and_a_file_of_hooks_are_known_whatever_their_capitals(agent):
    (agent / ".claude" / "Settings.json").write_text(json.dumps({"model": "x"}))
    (agent / ".claude" / "skills" / "p").mkdir(parents=True)
    (agent / ".claude" / "skills" / "p" / "Hooks.json").write_text("{}")
    assert ".claude/skills/p/Hooks.json" in slot._hooks_there(agent)
    brings = slot.own_settings(agent)
    if (agent / ".claude" / "settings.json").exists():                    # a disk that takes both for one
        assert brings == {".claude/settings.json": ["model"]}
    else:
        assert brings == {".claude/Settings.json": ["of a kind not known here"]}


@pytest.mark.parametrize("place", ["", "work"])
def test_a_claude_folder_that_is_a_link_is_asked_about(agent, tmp_path, place):
    page(tmp_path / "else" / "skills" / "s" / "SKILL.md", "mcpServers:\n  - own: {}\n")
    if place:
        (agent / place).mkdir()
    else:
        (agent / ".claude").rmdir()
    (agent / place / ".claude").symlink_to(tmp_path / "else")
    (name, told), = slot.own_settings(agent).items()
    assert name == f"{place}/.claude".lstrip("/") and told[:2] == ["a link", "mcpServers"]
    outside = slot._pages_outside(tmp_path / "other", agent, lambda p: "mcpServers" in slot._gives(p))
    assert outside == [agent / place / ".claude" / "skills" / "s" / "SKILL.md"], "in a project it is read too"


def test_what_no_walk_enters_is_one_list(agent):
    for skipped in ("node_modules", ".venv", "dist", "build"):
        (agent / skipped / ".claude-plugin").mkdir(parents=True)
        (agent / skipped / ".claude-plugin" / "plugin.json").write_text(HOOKED)
    assert set(slot.own_settings(agent)) == {f"{n}/.claude-plugin/plugin.json" for n in ("dist", "build")}, "a built thing can be a plugin"


def test_a_page_nobody_may_read_and_a_folder_too_deep_are_refused_by_name(agent, monkeypatch):
    shut = page(agent / ".claude" / "skills" / "s" / "SKILL.md")
    shut.chmod(0)
    try:
        if not os.access(shut, os.R_OK):
            for ask in (slot.own_settings, slot._own_sums, slot._hooks_there, slot._texts_that_run):
                with pytest.raises(Refused, match="SKILL.md.*cannot be read"):
                    ask(agent)
            from click.testing import CliRunner
            from chainaios.cli import main
            said = CliRunner().invoke(main, ["agent", "look", str(agent)])
            assert said.exit_code == 1 and "cannot be read" in said.output and "looked 1" not in said.output
    finally:
        shut.chmod(0o600)
    at = agent / ".claude" / "skills" / Path(*["d"] * 300)
    at.mkdir(parents=True)
    import sys
    most = sys.getrecursionlimit()
    sys.setrecursionlimit(200)
    try:
        with pytest.raises(Refused, match="too deep"):
            slot.own_settings(agent)
    finally:
        sys.setrecursionlimit(most)
