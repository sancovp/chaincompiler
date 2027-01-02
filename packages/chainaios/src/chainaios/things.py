"""things.py — the things ChainCompiler's own compilers make, each told with its steps, for the self-interpreter (DESIGN.md §14).

Each says when one wants it, how its text is written, and which compiler takes it. The compilers are the ones beneath; here stands only how a
plain text becomes what they are given. The self-interpreter tries every one in a folder that is gone afterwards before it writes."""
from __future__ import annotations

import json
from pathlib import Path
import re
import tempfile

import accc
import corcc
import sccc
from accc.acts import IN_A_LINE
from accc.render import attention_block, parse_ac
from chaincompiler import prompt, slugify
from chaincompiler.answer import Fault, Refused, Said, Thing, Unfinished
from chaincompiler.standing import place_texts, wrote
from corcc.notation import Move, PersonaSpec
from skilltree import Skill

OURS = "chaincompiler"
GROUPS = [
    {"name": "chains", "says": "Ways to think or to go about something, written so that they can be checked."},
    {"name": "agents", "says": "Somebody who works by such chains: a folder one goes into and becomes."},
    {"name": "prompts", "says": "What a model is told, block by block."},
    {"name": "kinds", "says": "A new kind of chain or of thing, told in one file, and the compiler for it."},
]
_NAMED = "`name:` what it is called, small letters and hyphens. `when:` when somebody wants it, a sentence that begins with WHEN"
_ORDER = "`order` names the parts as they follow each other: `x+` one or more, `x*` any number, `x?` one or none, `(x|y)` one of the two."
_BRACES = "`{x}` is its words, and `{x*…}` writes what stands before its own closing brace once for each x; a piece within a piece closes before the outer one, `{x*… {y*…}}`"
_PART = "Is it a part of a bigger chain, its `when:` says so: `WHEN <that chain> comes to this step`"


# ── what the texts share ──
def _name(said: Said, step: str) -> str:
    name = said.get("name")
    if not name:
        raise Unfinished(step)
    if not re.search(r"[A-Za-z0-9]", name):
        raise Refused(Fault(f"`name:` is {name!r}", "it needs a letter or a digit"))
    return name


def _words(said: Said, step: str) -> tuple[str, str]:
    """What a skill is called, and the line it is found by, when it is wanted. One that is wrong is told before one that is missing."""
    line = _line(said)
    name = _name(said, step)
    if not line:
        raise Unfinished(step)
    return name, line


def _line(said: Said) -> str:
    when = said.get("when")
    if when and not re.search(r"\bwhen\b", when, re.I):
        raise Refused(Fault(f"`when:` says {when!r}, and no moment", "say WHEN somebody wants it: `when: WHEN a plant wilts: find out what it lacks`"))
    return when


def _only(said: Said, known: set[str]) -> None:
    wrong = [*said.wrong(), *said.not_known(known)]
    if wrong:
        raise Refused(*wrong)


def _read(chain: str) -> tuple[list[str], str | None]:
    """A chain's foci and what it holds at its end; whatever is wrong with it is said of a chain, since a persona's moves are one too."""
    try:
        return parse_ac(chain)
    except ValueError as exc:
        raise Refused(Fault(str(exc).removeprefix("not an attention chain: "))) from None


def _one_chain(said: Said, step: str) -> tuple[str, list[str], str]:
    """The one chain of a text, its foci and what it holds at its end."""
    if not said.chains:
        raise Unfinished(step)
    if len(said.chains) > 1:
        raise Refused(Fault(f"{len(said.chains)} chains stand there", "one is made at a time; a chain stands on one line, however long"))
    foci, held = _read(said.chains[0])
    if not foci or not held:
        raise Refused(Fault(f"{said.chains[0]!r} " + ("has nothing it comes to" if foci else "has no step before its end"), "end it between bars, `[LookAtIt] ⇒ |SayWhatItIs|`"))
    return said.chains[0], foci, held


def _rune(page: Skill) -> str | None:
    held = re.search(r"^```rune\n(.*?)\n```$", page.content, re.S | re.M)
    return held[1].strip() if held else None


def _loads(page: Skill) -> list[Fault]:
    return [Fault(str(p)) for p in page.problems()]


# ── an attention chain ──
def _ac(text: str, into: Path, where: Path) -> list[Path]:
    said = Said.of(text, "chain")
    _only(said, {"name", "when"})
    chain, foci, held = _one_chain(said, "chain")
    with tempfile.TemporaryDirectory() as tmp:
        wrong = accc.gate(accc.forge("one", [chain], db=str(Path(tmp) / "gate.db")), chain)[0]
    if wrong:
        from chaincompiler import says
        raise Refused(*(says(v) for v in wrong))
    name, line = _words(said, "name")
    return [Path(accc.package(name, chain, out_dir=str(into), description=line)).parent]


def _ac_again(folder: Path) -> list[Fault] | None:
    page = Skill.read(folder, errors="replace")
    if page.get("kind") != "attention-chain":
        return None
    chain = _rune(page)
    if not chain:
        return [*_loads(page), Fault("its page holds no chain", "make it again")]
    try:
        block = attention_block("", chain).split("\n", 1)[1]
    except ValueError as exc:
        return [*_loads(page), Fault(str(exc))]
    return _loads(page) + ([] if block in page.content else [Fault("its page tells other steps than its chain has", "make it again from the chain")])


# ── a chain of reasoning ──
def _cor(text: str, into: Path, where: Path) -> list[Path]:
    said = Said.of(text, "moves", "chain")
    chain, foci, held = _one_chain(said, "moves")
    moves = [*foci, held]
    twice = sorted({m for m in moves if moves.count(m) > 1})
    if twice:
        raise Refused(Fault(f"{', '.join(twice)} is a move twice", "give each move a name of its own, so that its words can be told apart"))
    _only(said, {"name", "when", "blurb", *(m.lower() for m in moves)})
    name, line = _words(said, "name")
    if any(not said.get(m) for m in moves):
        raise Unfinished("name")
    spec = PersonaSpec(name=name, moves=tuple(Move(m, (said.get(m),)) for m in moves), blurb=said.get("blurb"))
    with tempfile.TemporaryDirectory() as tmp:
        return [Path(corcc.package(corcc.forge_persona(spec, db=str(Path(tmp) / "gate.db")), out_dir=str(into), description=line)).parent]


def _cor_again(folder: Path) -> list[Fault] | None:
    page = Skill.read(folder, errors="replace")
    if page.get("kind") != "chain-of-reasoning":
        return None
    chain = _rune(page)
    if not chain:
        return [*_loads(page), Fault("its page holds no chain", "make it again")]
    try:
        foci, held = parse_ac(chain)
    except ValueError as exc:
        return [*_loads(page), Fault(str(exc))]
    lacks = [m for m in [*foci, *([held] if held else [])] if f"[{m}:" not in page.content]
    return _loads(page) + ([Fault(f"its paragraph has no place for {', '.join(lacks)}", "make it again from the chain")] if lacks else [])


# ── a skill chain ──
def _sc(text: str, into: Path, where: Path) -> list[Path]:
    said = Said.of(text, "sequence", "chain")
    _only(said, {"name", "when"})
    if not said.chains:
        raise Unfinished("sequence")
    if len(said.chains) > 1:
        raise Refused(Fault(f"{len(said.chains)} chains stand there", "one is made at a time, on one line"))
    try:                                                     # that its steps are there and joined is looked at before its name is asked for
        with tempfile.TemporaryDirectory() as tmp:
            sccc.package("one", said.chains[0], out_dir=tmp, skills_dir=str(where))
    except ValueError as exc:
        why = str(exc).removeprefix("cannot compile SC 'one': ")
        gone = [ref for kind, ref in re.findall(r"\[(ac|cor|skill):([^\]]+)\]", said.chains[0]) if f"'{slugify(ref)}'" in why] if why.startswith("unresolved steps") else []
        here = sorted({p.parent.name for p in where.glob("*/SKILL.md")})
        raise Refused(Fault(f"there is no skill {', '.join(gone)} in {where}", (f"there are {', '.join(here)}; " if here else "") + "name one that is there, or say `where` its folder lies") if gone else Fault(why)) from None
    name, line = _words(said, "name")
    return [Path(sccc.package(name, said.chains[0], out_dir=str(into), skills_dir=str(where), description=line)).parent]


def _sc_again(folder: Path) -> list[Fault] | None:
    import json
    file = Path(folder) / "chain.json"
    page = Skill.read(folder, errors="replace")
    if not file.is_file():
        return None
    try:
        steps = json.loads(file.read_text(encoding="utf-8"))["steps"]
        names = [s["skill"] for s in steps if "skill" in s]
    except (ValueError, KeyError, TypeError):
        return [*_loads(page), Fault("its `chain.json` cannot be read", "make it again")]
    lacks = [n for n in names if f"`{n}`" not in page.content and n not in page.content]
    return _loads(page) + ([Fault(f"its page doesn't name its step {', '.join(lacks)}", "make it again")] if lacks else [])


# ── a chain whose steps hand things on, told in one file ──
def _asks(text: str, into: Path, where: Path) -> list[Path]:
    import tomllib
    from chaincompiler.compiler import toml_text
    from .chain import make
    if not text.strip():
        raise Unfinished("name")
    try:
        spec = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        raise Refused(Fault(f"the file cannot be read: {exc}")) from None
    for step in (spec.get("step") or {}).values() if isinstance(spec.get("step"), dict) else ():
        if isinstance(step, dict) and isinstance(step.get("skill"), str):
            step["skill"] = str((where / step["skill"]).resolve())             # a step that is there is named from where the caller works
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp) / "chain.toml"
        file.write_text(toml_text(spec), encoding="utf-8")
        page, _ = make(file, into)
    return [*(into / slugify(name) for name in spec["step"]), page.parent]


# ── a whole language ──
def _language(text: str, into: Path, where: Path) -> list[Path]:
    from .construct import construct_language
    said = Said.of(text, "attention[ _]chain", "chain")
    moves_text = said.get("moves")
    moves = []
    if moves_text:
        foci, held = _read(moves_text)
        moves = [*foci, *([held] if held else [])]
        if not held:
            raise Refused(Fault(f"`moves:` {moves_text!r} has nothing it comes to", "end it between bars"))
    _only(said, {"name", "when", "persona", "moves", *(m.lower() for m in moves)})
    chain, _, _ = _one_chain(said, "attention_chain")
    _line(said)
    if not moves or not said.get("persona") or any(not said.get(m) for m in moves):
        raise Unfinished("persona")
    name, line = _words(said, "name")
    spec = PersonaSpec(name=said.get("persona"), moves=tuple(Move(m, (said.get(m),)) for m in moves))
    with tempfile.TemporaryDirectory() as tmp:
        made = construct_language(name, ac_chain=chain, cor_persona=spec, db=str(Path(tmp) / "gate.db"), skills_dir=str(into), out_dir=str(into))
        sccc.package(name, made.sequence, out_dir=str(into), skills_dir=str(into), description=line)
    return [made.ac.parent, made.cor.parent, made.sc.parent]


# ── an agent ──
_AGENT = {"name", "domain", "blurb", "moves"}


def _agent(text: str, into: Path, where: Path) -> list[Path]:
    from .gba import make_gba
    from .order import BY_MEANING
    said = Said.of(text, "atoms")
    if said.wrong():
        raise Refused(*said.wrong())
    if said.chains:
        raise Refused(Fault("a chain stands there without a name", "each of its atoms has one: `look-at-it: [LookAtIt] ⇒ |SayWhatItIs|`"))
    foci, held = _read(said.get("moves")) if said.get("moves") else ([], None)
    if said.get("moves") and not held:
        raise Refused(Fault(f"`moves:` {said.get('moves')!r} has nothing it comes to", "end it between bars"))
    moves = [*foci, *([held] if held else [])]
    cues = {m: said.get(m) for m in moves}
    more = {k: v for k, v in said.fields.items() if k not in _AGENT and k not in {m.lower() for m in moves}}
    chains = {k: v for k, v in more.items() if v.startswith(("[", "|")) or "⇒" in v}
    blocks = {said.written[k]: v for k, v in more.items() if k not in chains} if moves else {}      # who it is, in plain words
    atoms, wrong = {}, []
    for name, told in chains.items():
        chain, _, line = told.partition(" — ")
        try:
            parse_ac(chain.strip())
            atoms[slugify(name)] = (chain.strip(), line.strip()) if line.strip() else chain.strip()
        except ValueError as exc:
            wrong.append(Fault(f"`{said.written[name]}:` " + str(exc).removeprefix("not an attention chain: ")))
    if wrong:
        raise Refused(*wrong)
    if not all(said.get(k) for k in _AGENT):
        raise Unfinished("name")
    if not atoms:
        raise Unfinished("atoms")
    spec = PersonaSpec(name=said.get("name"), blurb=said.get("blurb"), moves=tuple(Move(m, (cues[m],) if cues[m] else ()) for m in moves))
    folder = into / slugify(said.get("name"))
    if folder.exists():
        raise Refused(Fault(f"{folder} is there already", "give the agent another name, or put a new part into the one that is there: make that part `into` its folder"))
    into.mkdir(parents=True, exist_ok=True)
    return [make_gba(slugify(said.get("domain")), folder, atoms=atoms, persona=spec, blurb=said.get("blurb"), role_block=_role(spec, slugify(said.get("domain")), blocks) if blocks else None,
                     order=BY_MEANING, record=not _aside(into)).root]


def _role(who: PersonaSpec, domain: str, blocks: dict[str, str]) -> str:
    """Who an agent is, where more is said of it than its blurb: the role of a seated persona (`gba.SeatedRoleSyntax`), its blocks beneath who
    it is, each headed by its kind as a persona's are."""
    from .gba import _persona_role_block
    return _persona_role_block(domain, who, blocks="\n\n".join(f"## {kind.replace('_', ' ').strip().title()}\n\n{said}" for kind, said in blocks.items()))


def _aside(folder: Path) -> bool:
    """Whether a folder is one a thing is only tried in."""
    return folder.name.startswith(ASIDE)


ASIDE = ".si-tried-"


def _agent_again(folder: Path) -> list[Fault] | None:
    from .gba import check_gba
    if not (Path(folder) / "gba.json").is_file():
        return None
    found = check_gba(folder)
    said = {"violations": "its tree can't be walked", "missing_sources": "a source is gone", "unlisted_skills": "a skill that isn't in its tree", "unparsed_frontmatter": "a page that wouldn't load",
            "edited_bodies": "a page of its tree changed by hand", "changed_by_hand": "changed by hand"}
    out = [Fault(f"{what}: {one}") for key, what in said.items() for one in found[key]]
    if out or found["closed"]:
        return out
    return [Fault("its tree is not the one its manifest tells", "chaincompiler gba rebuild")]


# ── a new kind ──
def _file_of(text: str, step: str, tmp: str) -> Path:
    if not text.strip():
        raise Unfinished(step)
    file = Path(tmp) / "told.toml"
    file.write_text(text, encoding="utf-8")
    return file


def _compiler(text: str, into: Path, where: Path) -> list[Path]:
    from chaincompiler.compiler import ChainCompiler, make_package
    with tempfile.TemporaryDirectory() as tmp:
        return [make_package(ChainCompiler.load(_file_of(text, "name", tmp)), into)]


def _compiler_again(folder: Path) -> list[Fault] | None:
    from chaincompiler.compiler import ChainCompiler
    page = Skill.read(folder, errors="replace")
    if page.get("kind") != "compiler":
        return None
    try:
        return _loads(page) + [Fault(w) for w in ChainCompiler.load(Path(folder) / "SKILL.md").trial()]
    except (ValueError, OSError) as exc:
        return [*_loads(page), Fault(str(exc))]


def _family(text: str, into: Path, where: Path) -> list[Path]:
    from chaincompiler.compiler import ChainCompiler
    from chaincompiler.family import write_family
    said = Said.of(text)
    _only(said, {"name", "members"})
    if not said.get("members"):
        raise Unfinished("name")
    members = [m.strip() for m in said.get("members").split(",") if m.strip()]
    gone = [m for m in members if not (where / m).exists()]
    if gone:
        raise Refused(Fault(f"there is no {', '.join(gone)} in {where}", "name each by its folder or its file, from where you work"))
    loaded = [ChainCompiler.load(where / m) for m in members]
    return write_family(_name(said, "name"), loaded, into)[1]


def _thing(text: str, into: Path, where: Path) -> list[Path]:
    from chaincompiler.kind import Thing as Made
    with tempfile.TemporaryDirectory() as tmp:
        return [Made.load(_file_of(text, "name", tmp)).make(into).parent]


def _thing_again(folder: Path) -> list[Fault] | None:
    from chaincompiler.kind import Thing as Made
    page = Path(folder) / "SKILL.md"
    if Made.made(page) is None:
        return None
    read = Skill.read(folder, errors="replace")
    try:
        body = Made.load(page).page()[1]
    except ValueError as exc:
        return [*_loads(read), Fault(str(exc))]
    return _loads(read) + ([] if body.strip() == read.content.strip() else [Fault("its page is not what the file at its end makes", "mend the file, and make it again")])


_CHAIN = "[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|"
_LEND = '''name = "lend-a-tool"
description = "WHEN somebody asks to borrow a tool, hear what it is for, have it allowed, and answer."
result = "TheAnswerIsWritten"

[step.hear-it]
chain = "[ListenToTheRequest] ⇒ [AskWhatItIsFor] ⇒ |SayWhatIsAsked|"
requires = "request"
makes = "purpose"

[step.write-the-answer]
chain = "[ReadWhatWasAllowed] ⇒ [ChooseTheWords] ⇒ |WriteTheAnswer|"
requires = "purpose, permission"
makes = "answer"
'''
_DRILL = '''name = "firedrillcc"
kind = "drill"
title = "drill"
about = "This is a **drill**: what sets it off, what is done, one thing after another, and what is so when it is over."
order = "alarm steps+ end"
refuses = [
    "[StateTheGoal] ⇒ [ListTheConstraints] ⇒ |ChooseThePlan|",
    "[when:The bell rings] ⇒ |Everybody is out|",
]

[parts]
alarm = "[when:*]"
steps = "[do:*]"
end = "|*|"

[writes]
description = "WHEN {alarm}: lead the people through the drill {name}, until {end}."
block = """
It is set off when: {alarm}
{steps*
{n}. {it}}

It is over when: {end}

Say one step, wait until it is done, and only then say the next."""

[examples]
house = [
    "[when:The bell rings] ⇒ [do:Leave everything where it is] ⇒ [do:Take the nearest stairs] ⇒ |Everybody is out|",
    "[when:Smoke is seen] ⇒ [do:Ring the bell] ⇒ |Everybody has heard it|",
]
'''
_SEEDS = '''name = "spring-seeds"
this = """
Tray: the window sill
  Tomato | 1 cm deep, 8 weeks
  Basil | on top, 6 weeks
Tray: the cellar
  Leek | 1 cm deep, 10 weeks
"""

[kind]
title = "seed box"
about = "Which seeds stand in which tray, and what each needs."
order = "tray+"
refuses = ["Tomato | 1 cm deep", "Tray: the window sill"]

[kind.parts.tray]
line = "Tray: {place}"
order = "seed+"
parts = { seed = "{name} | {needs:, }" }

[kind.writes]
description = "Say what is sown where, WHEN somebody sows or asks for a seed."
page = """
# {name}

{tray*## {place}
{seed*- {name}: {needs:, }
}}"""
'''

# ── a prompt, and a CLAUDE.md ──
_ROW = ("Write its blocks in their order, as JSON, each by its `type`: `Role` (`role`, `mission`), `Text` (`text`), `Heading` (`text`, `level`), `Section` (`heading`, `body`), `BulletList` (`items`, `title`), "
        "`KeyValue` (`pairs`, `title`), `Fenced` (`content`, `lang`), `Template` (`template` with its `{slots}`, `values`), `AttentionChain` (`foci`, `held`), `ChainOfReasoning` (`name`, `foci`, `held`, `cues`, "
        "`decision`), `SkillChain` (`steps`, `goal`), `Group` (`pieces`). No block has to be there. In a chain's fields a step is its name alone; a chain in the words of another block is written whole. For example:\n\n")
_PLANT_PROMPT = """{"name": "plant-doctor",
 "description": "Says what a plant lacks, from what somebody sees on it",
 "blocks": [
  {"type": "Role", "role": "a plant doctor", "mission": "say what one plant lacks"},
  {"type": "AttentionChain", "foci": ["FeelTheSoil", "LookUnderTheLeaves"], "held": "SayWhatItLacks"},
  {"type": "Section", "heading": "Answer", "body": "One sentence on what it lacks, and one on what to do today."}
 ]}
"""
_SHED = """{"blocks": [
  {"type": "Heading", "text": "The shed", "level": 1},
  {"type": "Text", "text": "What the street lends and gets back: each tool, who has it, and since when."},
  {"type": "KeyValue", "title": "What is here", "pairs": {"tools.csv": "a line for each tool", "lent/": "a page for each loan"}},
  {"type": "AttentionChain", "foci": ["AskWhatFor", "LookAtTheTool"], "held": "HandItOver"}
]}
"""


def _told_in_json(text: str, known: tuple[str, ...]) -> dict:
    try:
        said = json.loads(text)
    except ValueError as exc:
        raise Refused(Fault(f"it cannot be read as JSON: {exc}", "a text in it stands between double quotes, and a new line within one is written \\n")) from None
    if not isinstance(said, dict):
        raise Refused(Fault("it is no table of named parts", 'begin it `{"blocks": [`'))
    wrong = [Fault(f"`{key}` means nothing here", f"there are {', '.join(f'`{k}`' for k in known)}") for key in said if key not in known]
    if "blocks" in said:
        wrong += prompt.faults(said["blocks"])
    if wrong:
        raise Refused(*wrong)
    return said


def _prompt(text: str, into: Path, where: Path) -> list[Path]:
    said = _told_in_json(text, ("name", "description", "blocks"))
    name = said.get("name")
    if name is not None and (not isinstance(name, str) or not re.search(r"[A-Za-z0-9]", name)):
        raise Refused(Fault(f"`name` is {name!r}", "it needs a letter or a digit"))
    for step in ("blocks", "name", "description"):
        if not said.get(step):
            raise Unfinished("blocks" if step == "blocks" else "name")
    folder = into / slugify(name)
    place_texts(folder, prompt.template(slugify(name), said["blocks"], str(said["description"])))
    return [folder]


def _prompt_again(folder: Path) -> list[Fault] | None:
    try:
        told = json.loads((folder / "template.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    names = told.get("blocks") if isinstance(told, dict) else None
    if not isinstance(names, list) or not names or not all(isinstance(n, str) and n.endswith(".json") for n in names):
        return None                                          # a `template.json` of some other program's
    gone = [Fault(f"`{n}` is named in template.json, and lies nowhere beside it", "write it, or take its name out") for n in names if not (folder / n).is_file()]
    if gone:
        return gone
    blocks = []
    for n in names:
        try:
            blocks.append(json.loads((folder / n).read_text(encoding="utf-8")))
        except ValueError as exc:
            gone.append(Fault(f"{n} cannot be read as JSON: {exc}"))
    return gone or prompt.faults(blocks)


def _claude_md(text: str, into: Path, where: Path) -> list[Path]:
    said = _told_in_json(text, ("blocks",))
    if not said.get("blocks"):
        raise Unfinished("blocks")
    place_texts(into, {"CLAUDE.md": prompt.render_prompt(*said["blocks"]).rstrip() + "\n"})
    return [into]


def _claude_md_again(folder: Path) -> list[Fault] | None:
    """Each chain in it, whoever wrote it. One that holds none is right where it was made here, and says nothing that could be looked at where it was not."""
    from .aios import Folder
    file = Folder(folder).claude_md
    text = file.read_text(encoding="utf-8", errors="replace") if file.is_file() else ""
    return prompt.chains_wrong(text) if prompt.chains_in(text) or "CLAUDE.md" in wrote(folder, by="chaincompiler") else None


THINGS = [
    Thing("attention_chain", "chains", "A few acts in their order, and what they come to. It is not said aloud: it steers how somebody thinks.",
          "Take this WHEN something is to be looked at or done in the same order each time.",
          (("chain", f"Write the chain on one line, {IN_A_LINE}. The last one stands between bars: it is what all of it comes to. One word each, letters, digits and `_`."),
           ("name", f"{_NAMED}. {_PART}. For example:\n    name: look-at-the-plant\n    when: WHEN a house plant wilts: find out what it lacks")),
          f"name: look-at-the-plant\nwhen: WHEN a house plant wilts: find out what it lacks\n{_CHAIN}\n",
          _ac, _ac_again, "chaincompiler-accc", (("forge-attention-chain", OURS, "use"),),
          next="It can be a step of a `skill_chain`, as `[ac:{name}]`. An agent takes it into its tree: make it once more `into` that agent's folder."),
    Thing("chain_of_reasoning", "chains", "It is said aloud as one paragraph that goes through its moves in order and ends in a decision.",
          "Take this WHEN something has to be decided, and the reasons are to be heard the same way each time.",
          (("moves", "Write its moves as a chain on one line, each one word that begins with its verb. The last, between bars, is where it decides:\n"
                     "    [HearTheWish] ⇒ [WeighTheRisk] ⇒ |GiveTheAnswer|"),
           ("name", f"{_NAMED}. Then a line for each move, a few words it is said with. For example:\n    name: lend-or-not\n"
                     "    when: WHEN a neighbour asks to borrow something: decide whether it is lent\n    HearTheWish: she asks for\n    WeighTheRisk: what could go wrong is\n    GiveTheAnswer: so I say")),
          "name: lend-or-not\nwhen: WHEN a neighbour asks to borrow something: decide whether it is lent\n[HearTheWish] ⇒ [WeighTheRisk] ⇒ |GiveTheAnswer|\n"
          "HearTheWish: she asks for\nWeighTheRisk: what could go wrong is\nGiveTheAnswer: so I say\n",
          _cor, _cor_again, "corcc", (("forge-cor", OURS, "use"),),
          next="It can be a step of a `skill_chain`, as `[cor:{name}]`. An agent takes it into its tree: make it once more `into` that agent's folder."),
    Thing("skill_chain", "chains", "Skills that are there already, done one after another: one page that says the order.",
          "Take this WHEN a work goes through several skills, always in the same order.",
          (("sequence", "Write the steps on one line, each its kind and the name of a skill that is there where you work (`where`): `[ac:x]` an attention chain, `[cor:x]` a chain of reasoning, `[skill:x]` any "
                     "other, `[choice:x]` one of those under that node of an agent's tree. What it comes to stands between bars:\n    [ac:look-at-the-plant] ⇒ [cor:lend-or-not] ⇒ |ThePlantIsCaredFor|"),
           ("name", f"{_NAMED}. {_PART}.")),
          "name: care-for-the-plant\nwhen: WHEN a plant is brought in: look at it, then decide\n[ac:look-at-the-plant] ⇒ [cor:lend-or-not] ⇒ |ThePlantIsCaredFor|\n",
          _sc, _sc_again, "sccc", (("forge-skillchain", OURS, "use"),),
          next="It can itself be a step of a `skill_chain`, as `[skill:{name}]`. An agent takes it into its tree: make it once more `into` that agent's folder."),
    Thing("chain_that_asks", "chains", "A chain whose steps say what each needs and what each gives, so that its page says where to stop and ask somebody.",
          "Take this WHEN steps hand things on to each other, or somebody has to say yes on the way.",
          (("name", "Write it whole as a TOML file: `name`, `description` (when it is wanted), `result`, and for each step `[step.<its name>]` with `chain`, or `skill`, the folder of one that is there; "
                    "`requires`, what has to be there before it, and `makes`, what is there after it, each a name in small letters, digits and hyphens, commas between two. What no step makes comes from a person. For example:\n\n" + _LEND),),
          _LEND, _asks, lambda folder: None, "chainaios", next="An agent takes it into its tree: make it once more `into` that agent's folder."),
    Thing("language", "chains", "An attention chain, a persona that reasons by it, and the skill chain that joins the two: three skills in one go.",
          "Take this WHEN one kind of work needs both an order of looking and somebody who decides.",
          (("attention_chain", f"Write the way to think as a chain on one line, {IN_A_LINE}."),
           ("persona", "Write who decides: `persona:` a name, `moves:` the moves as a chain, and a line for each move, a few words it is said with."),
           ("name", f"{_NAMED}.")),
          f"name: plant-care\nwhen: WHEN a plant is ill: look at it and decide what is done\n{_CHAIN}\npersona: Gardener\nmoves: [HearTheSigns] ⇒ [WeighTheCauses] ⇒ |ChooseTheCure|\n"
          "HearTheSigns: I see\nWeighTheCauses: it may be\nChooseTheCure: so we\n",
          _language, lambda folder: None, "chainaios", (("construct-language", OURS, "use"),),
          next="Each of the three can be a step of a `skill_chain`. An agent takes it into its tree: make it once more `into` that agent's folder."),
    Thing("agent", "agents", "A persona with chains of its own, in a folder one goes into and becomes: who it is, its rules, its skills in a tree, its memory.",
          "Take this WHEN work of one kind keeps coming, and somebody is to do it who knows how.",
          (("name", "Write who it is: `name:`, `domain:` what it is an agent of, one or two words, `blurb:` a line on what it does, `moves:` how it reasons, a chain. For example:\n    name: Lender\n    domain: lending\n"
                         "    blurb: lends what stands in the shed, and gets it back\n    moves: [HearTheWish] ⇒ [WeighTheRisk] ⇒ |GiveTheAnswer|\n  A line for a move, `HearTheWish: she asks for`, says with what words; it may be left out. More of who it is goes in blocks of plain words, each by its kind: `role:`, `voice:`, `rules:`, or a kind of your own."),
           ("atoms", "Write its atoms, the chains it thinks by, a line for each: a name and a chain, and after a long dash when it is wanted:\n    hand-it-over: [AskWhatFor] ⇒ [LookAtTheLadder] ⇒ |HandItOver| — WHEN a tool is lent")),
          "name: Lender\ndomain: lending\nblurb: lends what stands in the shed, and gets it back\nmoves: [HearTheWish] ⇒ [WeighTheRisk] ⇒ |GiveTheAnswer|\n"
          "hand-it-over: [AskWhatFor] ⇒ [LookAtTheLadder] ⇒ |HandItOver| — WHEN a tool is lent\n",
          _agent, _agent_again, "chainaios", (("make-agent", OURS, "use"),),
          next="It takes more chains: make one `into` its folder."),
    Thing("prompt", "prompts", "What a model is told once: an ordered row of blocks, kept as a folder that gives the same text every time.",
          "Take this WHEN the same words are to go to a model again and again, and nobody may send them broken.",
          (("blocks", _ROW + _PLANT_PROMPT),
           ("name", "`name` what it is called, small letters and hyphens, and `description` one line on what it does, both beside `blocks`.")),
          _PLANT_PROMPT, _prompt, _prompt_again, "chaincompiler", (("make-prompt", OURS, "use"),), file="template.json",
          next="Its text, in Python: `from prompt_engineering import render_template; render_template(\"{name}\", base=<the folder it lies in>)`."),
    Thing("claude_md", "prompts", "The `CLAUDE.md` of a folder, which Claude Code reads when it works there, written from blocks as a prompt is.",
          "Take this WHEN whoever works in a folder is to be told what it is and how to go about it.",
          (("blocks", _ROW + _SHED),),
          _SHED, _claude_md, _claude_md_again, "chaincompiler", file="CLAUDE.md",
          next="`check` looks at each chain in it again, also when somebody wrote on in it. A chain is all it can look at there: plain words stay plain words."),
    Thing("compiler", "kinds", "A compiler for a new kind of chain, made from one file; what it makes is a skill like any other.",
          "Take this WHEN steps have sorts of their own that no chain here has, and more than one such chain will be made.",
          (("name", "Write its file whole, as TOML: `name`, `kind`, `title` and `about`, what such a chain is; `[parts]`, each part by the sign it is known by; `order`, how they follow each other; `refuses`, chains it must not take; `[writes]`, the page a made one gets; "
                    f"`[examples]`, whole chains of the kind. It is tried on them before it is written. {_ORDER} A part is written `[word:*]`, `[*]` or `|*|`, the `*` whatever stands there; it has no blanks of its own "
                    f"(where it needs two, who and what, take `thing_of_a_kind`). In the page {_BRACES}, with "
                    "`{it}` its words and `{n}` its number. For example:\n\n" + _DRILL),),
          _DRILL, _compiler, _compiler_again, "chaincompiler",
          next="Where its folder lies, `{name}` can be made like anything else here: ask `how` for it."),
    Thing("compiler_family", "kinds", "What several compilers share, found by comparing them, and a blank form for the next one.",
          "Take this WHEN two compilers or more are made alike, and there will be another.",
          (("name", "Write `name:` one word for the family, and `members:` its compilers, each by its folder or its file from where you work, commas between them:\n    name: drills\n    members: firedrillcc, floodcc"),),
          "name: drills\nmembers: firedrillcc, floodcc\n",
          _family, lambda folder: None, "chaincompiler",
          next="Fill in the form, and `chaincompiler compiler new <the form> --family <the family's file>` makes the next compiler."),
    Thing("thing_of_a_kind", "kinds", "A thing with parts, and parts in them, and what such a thing is, both in one file: a dinner, a workshop, a seed box.",
          "Take this WHEN what is wanted is no row of steps but has parts that have parts of their own.",
          (("name", "Write its file whole, as TOML: `name`; `this`, a line for each part, what stands indented under a line being that part's; and `[kind]`, what such a thing is: how each line is written, what must be "
                    f"refused, and its page. {_ORDER} A part that holds others is a table of its own, as deep as the thing goes: `parts = {{ shelf = {{ line = \"Shelf: {{place}}\", order = \"jar+\", parts = "
                    f"{{ jar = \"{{what}} | {{grams}}\" }} }} }}`. In the page {_BRACES}. For example:\n\n" + _SEEDS),),
          _SEEDS, _thing, _thing_again, "chaincompiler",
          next="The next one of its kind is the same file with another `name` and another `this`."),
]

__all__ = ["ASIDE", "GROUPS", "OURS", "THINGS"]
