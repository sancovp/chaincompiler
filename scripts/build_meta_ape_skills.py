#!/usr/bin/env python3
"""build_meta_ape_skills.py — emit the meta-APE skill set into the chaincompiler PLUGIN (DESIGN.md §16).

meta-APE = each compiler build-function becomes a real SKILL. This assembles the FULL catalog —
  APE_CAPABILITIES (from prompt_engineering)  +  the *CC capabilities (forge AC/CoR/SC, construct a language)
— and emits one `skills/<name>/SKILL.md` per capability via APE's own write_skill (skillpack). "CC makes
everything": every capability skill is a CC/*CC build-function. No heaven anywhere.

    python scripts/build_meta_ape_skills.py            # writes skills/<name>/SKILL.md for each capability
"""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

from accc import HOW_TO_WRITE
from chainaios.things import THINGS
from prompt_engineering import Capability, APE_CAPABILITIES, emit_meta_ape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from uvline import command_line, python_line             # noqa: E402  (the one wording of a skill's uv line)

REPO = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO / "skills"
# this tree's release, from the version line (DESIGN.md §18) and never from whichever chaincompiler is installed
# the distributions each capability's Python imports (DESIGN.md §16): APE's at its lower bound (§4), ours by name
APE_RUN = ["agent-prompt-engineering>=0.3.0"]
CC_RUN = {"forge-attention-chain": ["chaincompiler-accc"], "forge-cor": ["corcc"],
          "forge-skillchain": ["sccc", "chaincompiler-accc", "corcc"],
          "construct-language": ["chainaios"]}


# every maker opens the base skill package first, then ChainCompiler's own context, then makes (DESIGN.md §0)
BASE_FIRST = ("**Open the base first.** Before making anything with this skill, open the `understand-something` skill "
              "of the base skill package for Claude Code (the plugin `paia-base-kit`), when it is installed, "
              "and read what the thing you are about to make is; then follow this skill, which makes it with "
              "ChainCompiler; what it makes is a native skill folder.")


# a page is found by its description: whoever packages a skill gives one that says when it is wanted
WHEN = ("**Say when it is wanted.** {gives}a line that begins with WHEN and says at what moment somebody "
        "needs it. {without} says what it is, and nobody finds it by what they want.")
PACKAGE = WHEN.format(gives="`package` takes `description=`: ", without="Without it the page")
SAY_WHEN = {"forge-attention-chain": PACKAGE, "forge-cor": PACKAGE, "forge-skillchain": PACKAGE,
            "construct-language": WHEN.format(gives="The call takes no description: open each of the three pages it wrote and give its "
                                                    "`description` ", without="As it is written it") + " What you write there stays when the language is constructed again."}

# an agent is a folder with a tree, a memory and a check, and one page makes it
TO_ITS_AGENT = {"make-persona": "**From a persona to its agent.** To have somebody who works as this persona, save the text as `role.md` and make "
                                "the agent with the skill `make-agent`; never write an agent's file by hand.",
                "persona-generator": "**From a persona to its agent.** To have somebody who works as this persona, save the text as `role.md` and "
                                     "make the agent with the skill `make-agent`; never write an agent's file by hand."}
AN_AGENT = ("**An agent that works by it**, whenever such work comes: make it with the skill `make-agent`; never write an agent's file "
            "by hand.")


# those that make a thing of the self-interpreter's list: their page says what the list says, one text and not two (DESIGN.md §14)
MAKES = {"forge-attention-chain": "attention_chain", "forge-cor": "chain_of_reasoning", "forge-skillchain": "skill_chain", "construct-language": "language",
         "make-prompt": "prompt"}


def by_the_si(name: str) -> tuple[str, str]:
    """A thing's line and its page: when one wants it, its steps, and the three calls that make it."""
    thing = next(t for t in THINGS if t.name == MAKES[name])
    when = thing.when.removeprefix("Take this ").rstrip(".")
    steps = "\n\n".join(f"{n}. `{step}`: {text}" for n, (step, text) in enumerate(thing.steps, 1))
    needs, first, lies = "", "", "skills" if thing.file == "SKILL.md" else "prompts"
    if name == "forge-skillchain":
        needs = "Each step has to be a skill that is there already, so here the two are made first.\n\n"
        first = "".join(f"cat > {t.name}.txt <<'TEXT'\n{t.whole.rstrip()}\nTEXT\nchaincompiler make {t.name} {t.name}.txt --into skills\n"
                        for t in THINGS if t.name in ("attention_chain", "chain_of_reasoning"))
    return f"{when} - make {'an' if thing.called[0] in 'aeiou' else 'a'} {thing.called}. {thing.says}", (
        f"{thing.when} {thing.says}\n\n## Its text\n\n{steps}\n\n{needs}## Make it\n\nWrite the text into a file and hand it in. Without `--into` it is only looked at: it says what is wrong, or what "
        f"is still missing. This one is whole:\n\n```bash\n{first}cat > {thing.name}.txt <<'TEXT'\n{thing.whole.rstrip()}\nTEXT\nchaincompiler make {thing.name} {thing.name}.txt\n"
        f"chaincompiler make {thing.name} {thing.name}.txt --into {lies}\nchaincompiler check {lies}\n```\n\n`chaincompiler how` names everything else that can be made this way.\n\n## In a program of your own\n")


def with_run_line(cap: Capability, specs: list[str]) -> Capability:
    """The capability with its uv line stated before its body, so the skill says how a plugin install runs it."""
    body, line = in_acts(cap.body), cap.description
    if cap.name in MAKES:
        line, page = by_the_si(cap.name)
        body = f"{page}\n{body}"
    if any(sign in body for sign in ("⇒", "'foci'", "Move(")):                      # a page where a chain is written says how one is written
        body = "\n\n".join([HOW_TO_WRITE, body, *filter(None, [SAY_WHEN.get(cap.name)]), TO_ITS_AGENT.get(cap.name, AN_AGENT)])
    runs = [command_line("chainaios", "chaincompiler") + " Below it stands short, as `chaincompiler`."] if cap.name in MAKES else []
    return Capability(cap.name, line, "\n\n".join([BASE_FIRST, *runs, python_line(specs), body]))


# the terms of the examples APE's catalog shows, as acts: a chain copied from a page should move whoever reads it
IN_ACTS = {"'Symptom'": "'NameTheSymptom'", "'Repro'": "'ReproduceIt'", "'Bisect'": "'HalveWhatChanged'",
           "'Localize'": "'LocateTheFault'", "'RootCause'": "'NameTheRootCause'"}


def in_acts(body: str) -> str:
    for topic, act in IN_ACTS.items():
        body = body.replace(topic, act)
    return body


# ── the *CC build-function catalog (made of CC/*CC objects: accc / corcc / sccc / chainaios) ──────────
# each line that says when one wants it is the self-interpreter's (`by_the_si`), so none stands here
CC_CAPABILITIES = [
    Capability(
        "forge-attention-chain",
        "",
        "An attention chain is an INNER 'how to think' template. ACCC is made FROM chaincompiler's forge.\n\n"
        "```python\n"
        "import accc\n"
        "lang = accc.forge('debug', ['[NameTheSymptom] ⇒ [ReproduceIt] ⇒ |LocateTheFault|'], db='cc.db')\n"
        "accc.gate(lang, '[StateTheGoal] ⇒ [ReproduceIt] ⇒ |LocateTheFault|')   # lint a candidate against the language\n"
        "accc.package('debug', '[NameTheSymptom] ⇒ [ReproduceIt] ⇒ |LocateTheFault|', out_dir='skills',\n"
        "             description='WHEN something fails and nobody knows why: think it through before you change anything.')  # → <name>/SKILL.md\n"
        "```",
    ),
    Capability(
        "forge-cor",
        "",
        "A CoR is a SPOKEN paragraph that ends in a decision; it nests a forged AC. CORCC is made FROM ACCC.\n\n"
        "```python\n"
        "import corcc\n"
        "from corcc.notation import Move, PersonaSpec\n"
        "spec = PersonaSpec(name='Debugger', moves=(Move('ReproduceIt', ('I made it happen by',)), Move('NameTheCause', ('so the cause is',))), blurb='find the cause')\n"
        "persona = corcc.forge_persona(spec, db='cc.db')\n"
        "corcc.package(persona, out_dir='skills',\n"
        "              description='WHEN a fault is to be found aloud, step by step, down to its cause.')   # → <name>/SKILL.md (inner AC nested inside)\n"
        "```",
    ),
    Capability(
        "forge-skillchain",
        "",
        "An SC chains forged AC/CoR/skill steps toward a goal. SCCC is made FROM CORCC+ACCC+chaincompiler. Every step "
        "must already be a skill dir in `skills_dir` (or your skills), so this makes its two steps first.\n\n"
        "```python\n"
        "import accc, corcc, sccc\n"
        "from corcc.notation import Move, PersonaSpec\n"
        "accc.package('debug', '[NameTheSymptom] ⇒ [ReproduceIt] ⇒ |LocateTheFault|', out_dir='skills')          # the [ac:debug] step\n"
        "spec = PersonaSpec(name='Debugger', moves=(Move('ReproduceIt', ('I made it happen by',)), Move('NameTheCause', ('so the cause is',))))\n"
        "corcc.package(corcc.forge_persona(spec, db='cc.db'), out_dir='skills')                  # the [cor:Debugger] step\n"
        "seq = '[ac:debug] ⇒ [cor:Debugger] ⇒ |ShippedFix|'\n"
        "sccc.forge('ship', [seq], db='cc.db')\n"
        "sccc.package('ship', seq, out_dir='dist', skills_dir='skills',\n"
        "             description='WHEN a reported fault is to be found, mended and sent out.')   # → rollup <name>/SKILL.md\n"
        "```",
    ),
    Capability(
        "construct-language",
        "",
        "Mint a domain's attention chain, chain-of-reasoning, and a skill chain that chains them — a new "
        "domain language pre-powered with AC + CoR. Lives in chainaios (ABOVE the *CC).\n\n"
        "```python\n"
        "import chainaios\n"
        "bundle = chainaios.construct_language('triage',\n"
        "    ac_chain='[NameTheSymptom] ⇒ [AskWhoIsHit] ⇒ |SetTheSeverity|',\n"
        "    db='cc.db', skills_dir='skills', out_dir='dist')\n"
        "# bundle.ac / bundle.cor / bundle.sc → three SKILL.md packages\n"
        "```",
    ),
]


def main() -> int:
    catalog = ([with_run_line(c, APE_RUN) for c in APE_CAPABILITIES]
               + [with_run_line(c, CC_RUN[c.name]) for c in CC_CAPABILITIES])
    # flat skill dirs (skills/<name>/SKILL.md) — the plugin layout Claude Code auto-loads.
    # They are this program's pages, kept in git and written over: made aside, since the emitter writes over no page that stands.
    with tempfile.TemporaryDirectory() as aside:
        rep = emit_meta_ape(aside, caps=catalog, coordinate=False)
        for page in map(Path, rep["skills"]):
            (Path(SKILLS_DIR) / page.parent.name).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(page, Path(SKILLS_DIR) / page.parent.name / page.name)
    print(f"══ meta-APE: emitted {len(rep['skills'])} capability skills into {SKILLS_DIR} ══")
    for p in rep["skills"]:
        print("  ", Path(p).parent.name)
    print("\nAPE:", ", ".join(c.name for c in APE_CAPABILITIES))
    print("*CC:", ", ".join(c.name for c in CC_CAPABILITIES))
    return 0


if __name__ == "__main__":
    sys.exit(main())
