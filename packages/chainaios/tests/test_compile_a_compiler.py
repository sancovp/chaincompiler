"""Compile a compiler, compile a metacompiler (DESIGN.md §5): a kind nobody had written, made from one file and set in a
skill chain; accc made again from its file and from two families, held against accc by accc's own tests and side by side;
and each refusal, which writes nothing."""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import accc
import corcc
import pytest
from accc.notation import SEED_LANGUAGES
from chainaios.cli import main
from chaincompiler.compiler import ChainCompiler, make_package, read_spec, toml_text
from chaincompiler.family import Family
from chaincompiler.template import Template
from click.testing import CliRunner
from corcc.notation import Move, PersonaSpec
from skilltree import Skill

REPO = Path(__file__).resolve().parents[3]
FILES = REPO / "examples" / "compilers"
RITUAL = "[when:The kettle sings] ⇒ [do:Pour the water] ⇒ [do:Wait 3 minutes] ⇒ |The tea is ready|"


def run(*args) -> object:
    return CliRunner().invoke(main, ["compiler", *map(str, args)])


def imported(folder: Path):
    """A made package, imported from its own folder under a name of the test's, so none that is installed is in the way."""
    name = folder.name
    spec = importlib.util.spec_from_file_location(f"made_{name}", folder / "src" / name / "__init__.py",
                                                  submodule_search_locations=[str(folder / "src" / name)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("file", sorted(FILES.glob("*.toml")), ids=lambda f: f.stem)
def test_every_compilers_file_makes_a_package_whose_own_tests_pass(tmp_path, file):
    said = run("new", file, "--out", tmp_path)
    assert said.exit_code == 0, said.output
    folder = tmp_path / read_spec(file)["name"]
    assert read_spec(folder) == read_spec(file)
    made = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(folder / "tests")], cwd=folder,
                          capture_output=True, text=True, env={**os.environ, "PYTHONPATH": path_with(folder)})
    assert made.returncode == 0, made.stdout + made.stderr


def path_with(folder: Path) -> str:
    """A Python path on which the made package stands before any installed one of its name."""
    return os.pathsep.join([str(folder / "src"), *filter(None, [os.environ.get("PYTHONPATH")])])


# ── a kind nobody had written ────────────────────────────────────────────────────────────────────────────────────
def test_a_new_kind_takes_its_own_chain_and_refuses_a_foreign_one(tmp_path):
    ritual = imported(make_package(ChainCompiler.load(FILES / "ritual.toml"), tmp_path))
    language = ritual.forge("tea", ritual.COMPILER.examples["morning"], db=str(tmp_path / "r.db"))
    assert ritual.gate(language, RITUAL)[0] == []
    parts = ritual.parse(RITUAL)
    assert parts.cue == ["The kettle sings"] and parts.steps == ["Pour the water", "Wait 3 minutes"] and parts.end == "The tea is ready"
    attention = "[Goal] ⇒ [Constraints] ⇒ |Plan|"
    assert ritual.gate(language, attention)[0] and accc.gate(accc.forge("a", [attention], db=str(tmp_path / "a.db")), RITUAL)[0]
    for wrong in ("[do:Pour] ⇒ [when:Now] ⇒ |Ready|", "[when:Now] ⇒ |Ready|", "[when:Now] ⇒ [do:Pour]", "[when:Now] [do:Pour] ⇒ |Ready|",
                  "[when:Now] ⇒ [do:Pour] ⇒ |Ready| ⇒ |Again|", RITUAL + "\n[when:Now] ⇒", "just words", ""):
        assert ritual.gate(language, wrong)[0], wrong


def test_what_it_makes_stands_in_a_skill_chain_beside_an_attention_chain(tmp_path):
    import sccc
    ritual = imported(make_package(ChainCompiler.load(FILES / "ritual.toml"), tmp_path))
    skills = tmp_path / "skills"
    made = ritual.package("tea", RITUAL, out_dir=skills)
    accc.package("look-again", "[Seen] ⇒ [Missed] ⇒ |Look|", out_dir=str(skills))
    skill = Skill.read(made.parent)
    assert skill.name == "tea" and not skill.problems() and "2. Wait 3 minutes" in skill.content
    sequence = "[skill:tea] ⇒ [ac:look-again] ⇒ |Done|"
    assert sccc.lint(sccc.forge("s", [sequence], db=str(tmp_path / "s.db")), sequence)[0] == []
    rolled = sccc.package("tea-then-look", sequence, out_dir=str(tmp_path / "out"), skills_dir=str(skills)).read_text(encoding="utf-8")
    assert "tea" in rolled and "Lead the person through the ritual tea" in rolled


def test_a_strict_language_pins_whole_terms_and_a_shape_only_one_does_not(tmp_path):
    ritual = ChainCompiler.load(FILES / "ritual.toml")
    other = RITUAL.replace("Pour the water", "Pour the milk")
    for strict in (True, False):
        language = ritual.forge(f"t{strict}", [RITUAL], db=str(tmp_path / "t.db"), strict=strict)
        assert ritual.gate(language, RITUAL)[0] == []
        refused = ritual.gate(language, other)[0]
        assert bool(refused) is strict
    language = ritual.forge("ü", ["[when:Zwölf] ⇒ [do:Öffne] ⇒ |Fertig|"], db=str(tmp_path / "t.db"), strict=True)
    assert ritual.gate(language, "[when:Zwelf] ⇒ [do:Öffne] ⇒ |Fertig|")[0]


# ── what is refused, and writes nothing ──────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("change, says", [
    ({"refuses": [RITUAL]}, "which its file says it must refuse"),                       # takes a chain it must refuse
    ({"refuses": []}, "`refuses` names no chain"),
    ({"order": "steps+ cue end"}, "refuses its own example"),
    ({"order": "cue steps+ ending"}, "'ending', which is no part"),
    ({"parts": {"cue": "[when:*]", "steps": "[when:*]", "end": "|*|"}}, "written alike"),
    ({"writes": {"description": "d", "block": "Now {step}"}}, "{step} names nothing there is"),
    ({"writes": {"description": "d", "block": "Now {steps"}}, "never closed"),
    ({"name": "json"}, "a module of Python's own"),
    ({"colour": "red"}, "'colour' means nothing"),
])
def test_a_file_that_is_wrong_or_a_compiler_that_takes_what_it_must_refuse_writes_nothing(tmp_path, change, says):
    file, out = tmp_path / "wrong.toml", tmp_path / "out"
    file.write_text(toml_text({**read_spec(FILES / "ritual.toml"), **change}), encoding="utf-8")
    said = run("new", file, "--out", out)
    assert said.exit_code == 2 and says in said.output and "Traceback" not in said.output, said.output
    assert not out.exists()


def test_nothing_is_written_over_what_is_there(tmp_path):
    (tmp_path / "ritualcc").mkdir()
    (tmp_path / "ritualcc" / "mine.txt").write_text("mine")
    said = run("new", FILES / "ritual.toml", "--out", tmp_path)
    assert said.exit_code == 1 and "there already" in said.output
    assert [p.name for p in (tmp_path / "ritualcc").iterdir()] == ["mine.txt"]


def test_two_that_share_nothing_make_no_family_and_one_alone_none(tmp_path):
    out = tmp_path / "out"
    said = run("family", "none", FILES / "ritual.toml", FILES / "corcc.toml", "--out", out)
    assert said.exit_code == 2 and "share nothing" in said.output and not out.exists()
    said = run("family", "one", FILES / "ritual.toml", "--out", out)
    assert said.exit_code == 2 and "two compilers or more" in said.output and not out.exists()


# ── the family ───────────────────────────────────────────────────────────────────────────────────────────────────
def family(tmp_path: Path, name: str, *members: str) -> Family:
    said = run("family", name, *(FILES / f"{m}.toml" for m in members), "--out", tmp_path)
    assert said.exit_code == 0, said.output
    return Family.load(tmp_path / f"{name}.toml")


def test_a_family_gives_each_member_back_and_asks_for_nothing_it_shares(tmp_path):
    thinking = family(tmp_path, "thinking", "accc", "corcc", "review")
    for member in ("accc", "corcc", "review"):
        compiler = ChainCompiler.load(FILES / f"{member}.toml")
        form = thinking.form_of(compiler)
        assert set(thinking.shared) == {"parts", "one_word"} and not set(form) & set(thinking.shared)
        assert thinking.fill(form).spec() == compiler.spec()
    blank = (tmp_path / "thinking-form.toml").read_text(encoding="utf-8")
    asked = [line for line in blank.splitlines() if line and not line.startswith("#")]
    assert "[parts]" not in asked and 'title = ""' in asked


def test_a_family_of_what_a_family_made_is_that_family_again(tmp_path):
    first = Family.of("f", [ChainCompiler.load(FILES / f"{m}.toml") for m in ("accc", "corcc")])
    made = [first.fill(first.form_of(ChainCompiler.load(FILES / f"{m}.toml"))) for m in ("accc", "corcc")]
    assert Family.of("f", made) == first and Family.load(written(tmp_path / "f.toml", first.text())) == first


def written(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


def test_a_form_that_leaves_something_out_or_says_a_shared_thing_otherwise_is_refused_by_name(tmp_path):
    family(tmp_path, "thinking", "accc", "corcc")
    said = run("new", tmp_path / "thinking-form.toml", "--family", tmp_path / "thinking.toml", "--out", tmp_path / "out")
    assert said.exit_code == 2 and not (tmp_path / "out").exists()
    said = run("new", FILES / "ritual.toml", "--family", tmp_path / "thinking.toml", "--out", tmp_path / "out")
    assert said.exit_code == 2 and "`parts` is shared" in said.output and "`writes.block` is shared" in said.output
    assert not (tmp_path / "out").exists()


# ── accc made again ──────────────────────────────────────────────────────────────────────────────────────────────
OWN = ChainCompiler.load(FILES / "accc.toml")


def made_from_a_family(*members: str) -> ChainCompiler:
    """accc from the family of `members`: what the family shares, and accc's own form for the rest."""
    of = Family.of("f", [ChainCompiler.load(FILES / f"{m}.toml") for m in members])
    assert of.apart(OWN) == {}
    return of.fill(of.form_of(OWN))


ACCC = {"its file": lambda: OWN, "a family it is of": lambda: made_from_a_family("accc", "corcc"),
        "a family it is not of": lambda: made_from_a_family("corcc", "review")}


@pytest.mark.parametrize("way", ACCC)
def test_accc_made_again_passes_acccs_own_tests_and_those_of_what_stands_on_it(tmp_path, way):
    folder = make_package(ACCC[way](), tmp_path)
    where = subprocess.run([sys.executable, "-c", "import accc; print(accc.__file__)"], capture_output=True, text=True,
                           env={**os.environ, "PYTHONPATH": path_with(folder)}, cwd=tmp_path)
    assert where.stdout.strip() == str(folder / "src" / "accc" / "__init__.py"), where.stdout + where.stderr
    tests = [str(REPO / "packages" / p / "tests") for p in ("accc", "corcc", "sccc")]
    ran = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *tests], cwd=tmp_path,
                         capture_output=True, text=True, env={**os.environ, "PYTHONPATH": path_with(folder)})
    assert ran.returncode == 0, ran.stdout[-3000:] + ran.stderr[-2000:]


def answer(call) -> tuple:
    try:
        return "gives", call()
    except ValueError:
        return ("refuses",)


CHAINS = [c for given in SEED_LANGUAGES.values() for c in given] + [
    line.strip() for f in sorted((REPO / "packages" / "accc" / "examples").glob("*.ac"))
    for line in f.read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("#")] + [
    "[A] ⇒ [B]", "[A]⇒[B]⇒|C|", "[A] ⇒\n[B] ⇒ |C|", "# why\n[A] ⇒ |C|", "[A] ⇒ |C|   # as it is", "A ⇒ B ⇒ |C|", "🔥 ⇒ |C|",
    "[A]:kind ⇒ |C|", "[A] <of- [B] ⇒ |C|", "[A] -feeds-> [B] → |C|", "[A] ⇒ |B| ⇒ [C]", "|A| ⇒ [B]", "[A] ⇒ |B:kind|",
    "[A] ⇒ [B] |C|", "[A] ⇒ ⇒ |C|", "⇒ [A]", "[A] ⇒", "[Root Cause] ⇒ |C|", "[Root-Cause] ⇒ |C|", "[Étape] ⇒ |C|", "[2nd] ⇒ |C|",
    "[ac:x] ⇒ |C|", "|C|", "A", "", "[A] ⇒ |B|\n[C] ⇒ |D|", "[A ⇒ |C|", "[A] ⇒ |C", "x := [A] ⇒ |B|",
    "[A] ⇒ |B| ⇒ |C|", "{[A] ⇒ [B]} ⇒ |C|", "${[A] ⇒ [B]} ⇒ |C|", "[A] ⇒ 📃 ⇒ |C|", "[A] ⇒ |{B ⇒ C}|"]

@pytest.mark.parametrize("way", ACCC)
def test_accc_and_the_one_made_again_answer_the_same(tmp_path, way):
    made = imported(make_package(ACCC[way](), tmp_path))

    def differences(chain: str) -> list[str]:
        out = []
        for what in ("parse_ac", "attention_block"):
            args = (chain,) if what == "parse_ac" else ("n", chain)
            if answer(lambda: getattr(accc, what)(*args)) != answer(lambda: getattr(made, what)(*args)):
                out.append(what)
        texts = [answer(lambda: Path(of.package("a name", chain, out_dir=str(tmp_path / at))).read_bytes())
                 for of, at in ((accc, "ours"), (made, "theirs"))]
        return out + (["package"] if texts[0] != texts[1] else [])

    assert {c: differences(c) for c in CHAINS if differences(c)} == {}

    corpora = [*SEED_LANGUAGES.values(), CHAINS[:1], ["[A] <of- [B] ⇒ |C|", "[A] → |C|"]]
    for n, corpus in enumerate(corpora):
        for strict in (False, True):
            ours, theirs = (of.forge(f"l{n}", corpus, db=str(tmp_path / f"{at}{strict}.db"), strict=strict)
                            for of, at in ((accc, "o"), (made, "t")))
            assert (ours.name, ours.scope, ours.rule_count, ours.strict) == (theirs.name, theirs.scope, theirs.rule_count, theirs.strict)
            assert accc.grammar(ours) == made.grammar(theirs)
            assert accc.prime(ours, corpus[0]) == made.prime(theirs, corpus[0])
            verdicts = [[(v.verdict, getattr(v, "token", None)) for v in of.gate(language, c)[0]]
                        for of, language in ((accc, ours), (made, theirs)) for c in CHAINS]
            half = len(verdicts) // 2
            assert verdicts[:half] == verdicts[half:], [c for c, a, b in zip(CHAINS, verdicts, verdicts[half:]) if a != b]


def test_corccs_file_writes_a_persona_with_no_cue_phrases_as_corcc_does(tmp_path):
    made = ChainCompiler.load(FILES / "corcc.toml")
    persona = PersonaSpec("Plain", tuple(Move(n, ()) for n in ("Look", "Weigh", "Choose")))
    ours = corcc.forge_persona(persona, db=str(tmp_path / "o.db"))
    chain = "[Look] ⇒ [Weigh] ⇒ |Choose|"
    assert made.package("Plain", chain, out_dir=tmp_path / "t").read_bytes() == corcc.package(ours, out_dir=str(tmp_path / "o")).read_bytes()
    assert made.prime(made.forge("Plain", [chain], db=str(tmp_path / "t.db")), chain) == corcc.prime(ours)


# ── a brace in a text ────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("text, there, gone", [
    ("a{gap? gaps {{{gap:,}}}} b", "a gaps {x,y} b", "a b"),                          # after a list, a name, words
    ("a{gap? {{{gap}}}} b", "a {x, y} b", "a b"),
    ("a{gap? {{gaps}}} b", "a {gaps} b", "a b"),
    ("a{gap?{{}}}b", "a{}b", "ab"),                                                   # at both edges of the piece
    ("a{gap?{{{{x}}}}}b", "a{{x}}b", "ab"),                                           # one pair in another
    ("a{gap*<{{{it}}}>}b", "a<{x}><{y}>b", "ab"),                                     # a piece for each of a list
    ("a{gap:{{}}}b", "ax{}yb", "ab"),                                                 # what a list is joined by
    ("a{gap?{{{end?{{{end}}}}}}}b", "a{{z}}b", "ab"),                                 # a piece within a piece, a pair in each
    ("a{gap?{{ {gap*{it};}}}}b", "a{ x;y;}b", "ab"),
    ("a{gap? {{ {end}}b", "a { zb", "ab"),                                            # an opening one alone
    ("a{gap? hold {end}}}}b", "a hold z}b", "a}b"),                                   # none opened there: the piece ends first
    ("{{a}}{gap?{end}}}}", "{a}z}", "{a}}"),
])
def test_a_brace_is_written_inside_a_piece_that_may_be_left_out(text, there, gone):
    template = Template(text, {"gap", "end"})
    assert template.write(gap=["x", "y"], end="z") == there
    assert template.write(gap=[], end="z") == gone


# ── a name that is installed already ─────────────────────────────────────────────────────────────────────────────
def named(tmp_path: Path, name: str) -> object:
    """`compiler new` over the ritual's file under another name."""
    file = tmp_path / "file.toml"
    file.write_text(toml_text({**read_spec(FILES / "ritual.toml"), "name": name}), encoding="utf-8")
    return run("new", file, "--out", tmp_path / "made")


@pytest.fixture
def installed(tmp_path, monkeypatch):
    """A folder of installed packages of the test's own, and a folder of commands."""
    site, commands = tmp_path / "site", tmp_path / "commands"
    site.mkdir(), commands.mkdir()
    monkeypatch.syspath_prepend(str(site))
    monkeypatch.setenv("PATH", str(commands), prepend=os.pathsep)

    def put(package: str, module: str | None = None, command: str | None = None) -> None:
        about = site / f"{package.replace('-', '_')}-3.1.dist-info"
        about.mkdir()
        (about / "METADATA").write_text(f"Metadata-Version: 2.1\nName: {package}\nVersion: 3.1\n", encoding="utf-8")
        (about / "top_level.txt").write_text(module or "", encoding="utf-8")
        if module:
            (site / f"{module}.py").write_text("", encoding="utf-8")
        if command:
            (commands / command).write_text("#!/bin/sh\n", encoding="utf-8")
            (commands / command).chmod(0o755)
    return put


def test_whoever_makes_a_compiler_named_like_an_installed_one_is_told_and_how_to_have_the_made_one(tmp_path):
    for name in ("accc", "corcc", "sccc"):
        said = named(tmp_path, name)
        folder = tmp_path / "made" / name
        assert said.exit_code == 0 and folder.is_dir(), said.output
        assert f"{name} is installed here already" in said.output and importlib.util.find_spec(name).origin in said.output
        assert f"use it: pip install -e {folder}" not in said.output
        assert f"-m venv {folder}/.venv" in said.output and f"{folder}/.venv/bin/{name} package" in said.output
        assert "another `name`" in said.output


def test_a_module_a_package_or_a_command_of_the_name_is_told_each_by_what_it_is(tmp_path, installed):
    installed("other-things", module="modulecc")
    installed("packagecc")
    installed("more-things", command="commandcc")
    assert "the module modulecc of other-things 3.1" in named(tmp_path, "modulecc").output
    assert "the package packagecc 3.1" in named(tmp_path, "packagecc").output
    assert f"the command {tmp_path / 'commands' / 'commandcc'}" in named(tmp_path, "commandcc").output


def test_a_name_a_made_compiler_stands_on_itself_is_told_to_be_changed_and_no_environment_is_offered(tmp_path):
    said = named(tmp_path, "honeyc").output
    assert "honeyc is installed here already" in said and "never" in said and "another `name`" in said and "venv" not in said


def test_a_name_nothing_has_is_told_nothing_of_and_the_made_one_made_again_in_its_place_is_not_in_its_own_way(tmp_path, installed):
    said = named(tmp_path, "freshcc").output
    folder = tmp_path / "made" / "freshcc"
    assert "installed here already" not in said and f"use it: pip install -e {folder}" in said
    installed("freshcc", command="freshcc")                                 # as `pip install -e` of that folder leaves it
    next((tmp_path / "site").glob("freshcc-*")).joinpath("direct_url.json").write_text(
        json.dumps({"url": folder.as_uri(), "dir_info": {"editable": True}}), encoding="utf-8")
    shutil.rmtree(folder)
    assert "installed here already" not in named(tmp_path, "freshcc").output


def test_the_reference_shows_a_compilers_file_whole_so_that_the_page_alone_is_enough():
    shown = (REPO / "REFERENCE.md").read_text(encoding="utf-8").split("### Make a compiler of your own")[1].split("```toml\n")[1].split("```\n")[0]
    file = (FILES / "ritual.toml").read_text(encoding="utf-8")
    assert shown == "".join(line for line in file.splitlines(keepends=True) if not line.startswith("#"))
