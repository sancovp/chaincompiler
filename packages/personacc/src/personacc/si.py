"""si.py — a persona, for the self-interpreter (DESIGN.md §14 · §6): what one is told of it, and how its text becomes one. The list
beside it, `data/si.json`, is written out from here (`scripts/build_si_list.py`)."""
from __future__ import annotations

from pathlib import Path

from accc.render import parse_ac
from chaincompiler.answer import Fault, Refused, Said, Thing, Unfinished, page_of
from corcc.notation import Move, PersonaSpec

from .forge import lint, lint_blocks, package
from .notation import Block, PersonaBundle

_KNOWN = {"name", "when", "blurb", "moves"}
_BEGINS = ("[", "|")


def _read(chain: str, of: str) -> tuple[list[str], str]:
    try:
        foci, held = parse_ac(chain)
    except ValueError as exc:
        raise Refused(Fault(f"`{of}:` " + str(exc).removeprefix("not an attention chain: "))) from None
    if not foci or not held:
        raise Refused(Fault(f"`{of}:` {chain!r} " + ("has nothing it comes to" if foci else "has no step before its end"), "end it between bars, `[LookAtIt] ⇒ |SayWhatItIs|`"))
    return foci, held


def make(text: str, into: Path, where: Path) -> list[Path]:
    said = Said.of(text, "blocks")
    if said.wrong():
        raise Refused(*said.wrong())
    if said.chains:
        raise Refused(Fault("a chain stands there without a name", "write what it is before it: `moves: [HearTheWish] ⇒ |GiveTheAnswer|`"))
    foci, held = _read(said.get("moves"), "moves") if said.get("moves") else ([], "")
    moves = [*foci, held] if held else []
    blocks = {k: v for k, v in said.fields.items() if k not in _KNOWN and k not in {m.lower() for m in moves}}
    if said.get("when") and "when" not in said.get("when").lower().split():
        raise Refused(Fault(f"`when:` says {said.get('when')!r}, and no moment", "say WHEN somebody wants it"))
    for name, words in blocks.items():                       # a block that begins as a chain is one, and is held to being one
        if words.startswith(_BEGINS):
            _read(words, name)
    if not all(said.get(k) for k in ("name", "blurb", "moves")) or any(not said.get(m) for m in moves):
        raise Unfinished("name")
    if not blocks:
        raise Unfinished("blocks")
    if not said.get("when"):
        raise Unfinished("when")
    spec = PersonaSpec(name=said.get("name"), blurb=said.get("blurb"), moves=tuple(Move(m, (said.get(m),)) for m in moves))
    chain = " ⇒ ".join([*(f"[{f}]" for f in foci), f"|{held}|"])
    bundle = PersonaBundle(name=spec.name, blurb=spec.blurb, acs=(chain,), cors=(spec,),
                           blocks=tuple(Block(kind=k, body=v, lang="rune" if v.startswith(_BEGINS) else "prose") for k, v in blocks.items()))
    wrong = lint(bundle) + lint_blocks(bundle)[0]
    if wrong:
        raise Refused(*dict.fromkeys(wrong))
    return [Path(package(bundle, str(into), description=said.get("when"))).parent]


def check(folder: Path) -> list[Fault] | None:
    page = page_of(folder)
    if page.get("kind") != "persona-bundle":
        return None
    out = [Fault(str(p)) for p in page.problems()]
    for line in page.content.splitlines():
        if line.startswith("[") and "⇒" in line:
            try:
                parse_ac(line)
            except ValueError as exc:
                out.append(Fault(str(exc)))
    return out


GROUPS = [{"name": "personas", "says": "Who somebody is, told so that it can be checked."}]
THINGS = [Thing(
    "persona", "personas", "Who somebody is, block by block, and how they reason, as a skill.",
    "Take this WHEN somebody is to be a certain one: to speak, judge or work as that one would.",
    (("name", "Write `name:`, `blurb:` one line on who it is, `moves:` how it reasons, a chain, and a line for each move, a few words it is said with. For example:\n    name: Gardener\n"
               "    blurb: looks after other people's plants\n    moves: [HearTheSigns] ⇒ [WeighTheCauses] ⇒ |ChooseTheCure|\n    HearTheSigns: I see\n    WeighTheCauses: it may be\n    ChooseTheCure: so we"),
     ("blocks", "Write its blocks, each by its kind and a colon: `role:`, `voice:`, `rules:`, or a kind of your own. In plain words, or as a chain; one that begins with a bracket has to be a whole chain. For example:\n"
               "    role: You take in plants that are not well.\n    before anything: [FeelTheSoil] ⇒ |SayWhatItLacks|"),
     ("when", "Write `when:` when somebody wants it, a sentence that begins with WHEN.")),
    "name: Gardener\nblurb: looks after other people's plants\nwhen: WHEN a plant is ill: be the one who finds out why\nmoves: [HearTheSigns] ⇒ [WeighTheCauses] ⇒ |ChooseTheCure|\n"
    "HearTheSigns: I see\nWeighTheCauses: it may be\nChooseTheCure: so we\nrole: You take in plants that are not well.\nbefore anything: [FeelTheSoil] ⇒ |SayWhatItLacks|\n",
    make, check, "personacc", (("make-persona", "chaincompiler", "use"),), next="To have somebody who works as this one, make an `agent` with the same moves.", make_at="personacc.si:make", check_at="personacc.si:check")]
