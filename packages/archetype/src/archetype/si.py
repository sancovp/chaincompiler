"""si.py — an archetype, for the self-interpreter (DESIGN.md §14 · §12): what one is told of it, and how its text becomes one. The list beside
it, `data/si.json`, is written out from here (`scripts/build_si_list.py`)."""
from __future__ import annotations

from pathlib import Path
import re

from chaincompiler.answer import Fault, Refused, Said, Thing, Unfinished, page_of

from .compile import compile_archetype
from .emit import emit_skill
from .validate import validate

_ASPECTS = {"persona": "persona", "shadow": "shadow", "self": "self_", "becoming": "becoming"}
_KNOBS = {"substrate", "domain", "conflict", "boundary"}

_MENDS = {                                                                # what `validate` finds, said to whoever wrote the text
    "C1": Fault("`shadow:` says the same as `persona:`, or nothing", "say what it does and denies: `shadow: enjoys being the one who judges`"),
    "C2": Fault("`self:` doesn't say that it holds both, what it shows and what it denies", "say it with `holds` or `both`: `self: holds the rule and the pleasure in it, and names both`"),
    "C4": Fault("`becoming:` names the figure itself, or nobody", "name another, one word: `becoming: Witness`")}


def make(text: str, into: Path, where: Path) -> list[Path]:
    said = Said.of(text)
    wrong = [*said.wrong(), *said.not_known({"name", "when", *_ASPECTS, *_KNOBS}),
             *(Fault(f"{chain!r} is a chain, and an archetype has none", "leave it out") for chain in said.chains)]
    if wrong:
        raise Refused(*wrong)
    if said.get("name") and not re.fullmatch(r"[A-Za-z][\w-]*", said.get("name")):
        raise Refused(Fault(f"`name:` is {said.get('name')!r}", "one word, a letter first: `Sage`"))
    if said.get("when") and "when" not in said.get("when").lower().split():
        raise Refused(Fault(f"`when:` says {said.get('when')!r}, and no moment", "say WHEN somebody wants it"))
    if not said.get("name") or not said.get("when"):
        raise Unfinished("name")
    made = compile_archetype(said.get("name"), knobs={k: said.get(k) for k in _KNOBS if said.get(k)},
                             **{own: said.get(word) for word, own in _ASPECTS.items() if said.get(word)})
    broken = validate(made)
    if broken:
        raise Refused(*(_MENDS.get(why.split(":")[0]) or Fault(why) for why in broken))
    return [Path(emit_skill(made, out_dir=into, description=said.get("when"))).parent]


def check(folder: Path) -> list[Fault] | None:
    page = page_of(folder)
    return [Fault(str(p)) for p in page.problems()] if page.get("kind") == "archetype" else None


GROUPS = [{"name": "personas", "says": "Who somebody is, told so that it can be checked."}]
THINGS = [Thing(
    "archetype", "personas", "A figure and what it goes through: how it shows itself, what it denies, what holds both, and whom it becomes.",
    "Take this WHEN a figure is to change as a story or a work goes on, and not to stay one and the same.",
    (("name", "Write `name:` one word, and `when:` when somebody wants it, a sentence that begins with WHEN. Known ones, such as Sage, Hero or Trickster, bring their own nature. Of any other, or to change it: `persona:` how it "
              "shows itself, `shadow:` what it denies, `self:` what holds both, `becoming:` who comes after it. `domain:` and `substrate:` say where it lives. For example:\n    name: Sage\n"
              "    when: WHEN a claim is reviewed: know it, and act on it\n    domain: reviewing claims"),),
    "name: Sage\nwhen: WHEN a claim is reviewed: know it, and act on it\ndomain: reviewing claims\n",
    make, check, "chaincompiler-archetype", make_at="archetype.si:make", check_at="archetype.si:check")]
