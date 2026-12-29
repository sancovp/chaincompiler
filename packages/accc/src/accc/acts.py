"""How a chain's terms are written, in the one wording every page and every agent carries, and a word of advice on a chain
whose terms name topics.

An attention chain steers an agent when each of its terms can be done. No grammar sees that: `[Soil]` and `[FeelTheSoil]`
are both terms of the notation, so the gate lets both by. `advice` reads the English words a term begins with, says what it
sees, and refuses nothing."""
from __future__ import annotations

import re

RIGHT = "[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|"
WRONG = "[Soil] ⇒ [Leaves] ⇒ [Place] ⇒ |Diagnosis|"

HOW_TO_WRITE = "\n".join([
    "**Each term is an act: what is done there, beginning with its verb.** A chain of topics is a table of contents, and "
    "steers nobody.",
    "",
    f"- right, for a house plant that wilts: `{RIGHT}`",
    f"- wrong: `{WRONG}`, the same work said as four things; nobody can do a `[Soil]`",
    "",
    "Read each term as an order to somebody: \"feel the soil\" can be obeyed, \"soil\" can't. The gate holds the shape alone "
    "and lets the wrong one by, so this is yours to look at.",
])
"""The rule, as a skill's page says it where a chain is written."""

IN_A_LINE = f"each term an act that begins with its verb, an order somebody could obey: `{RIGHT}`, never `{WRONG}`"
"""The rule in one line, for a command's help and an agent's own rules."""

VERBS = frozenset("""
accept add adjust admit advise allow analyse analyze annotate answer apply arrange ask assemble assert assess assign attend
authenticate avoid become begin bind bisect bound bring build calculate call carry catch categorize check choose cite clarify
classify clean clear close cohere collect combine commit compare compile compose compute conclude confirm connect consider
construct consult continue convert converge correct count cover create cut decide declare dedicate deduce deepen define deliver
derive describe detect determine diagnose discard distill divide do draft draw drop eliminate emit end enumerate escalate
estimate evaluate examine exclude execute exemplify explain explore extract feel fetch figure fill filter find finish fix
flag follow forge formulate gather generate get give go grade greet guess handle hang hear hide hierarchize highlight hold identify
ignore imagine infer inspect integrate intend interpret interrogate interview introduce invert investigate isolate judge
justify keep know lead learn leave let list listen localize locate look make mark match materialize measure mint mirror modify name
narrow negotiate normalize note notice observe offer open orient outline overcome pause perform pick plan point ponder
predict prepare present preempt prioritize probe produce propose prove pull purify put quantify rank read reassure recall
recommend reconcile record recontain reduce refine reflect reframe refuse reject relate release remember remove render repair
repeat rephrase replace report reproduce request resolve respond restate retrieve return reveal review revise roll run satisfy
say scan schedule search see select send sense separate sequence set settle show simplify simulate sketch smell sort speak
specialize specify spot start stop strip suggest summarize superpose surface synthesize take talk taste tell test thank think
track trace transcend translate treat triage trim try turn uncover understand unpack update use validate verify visualize wait
walk warn watch weigh welcome work write
""".split())
"""Words that open an order."""

EITHER = frozenset("""
address answer audit balance budget call cast cause chain challenge change check claim conflict contact cost cut decision design
diff document end estimate evidence experience feature feedback figure filter focus form frame function goal grade group guess
handle index interview issue judge label layer level limit link list look map mark match measure model name need nest note
object offer order outline pattern permit place plan plant point position present process profile program project prompt
question range rank reason record repro report request research resource result return review reward risk root route run
sample scale scope score search seat sequence set shape show signal sketch sort sound source stack stage state step store
stress structure study support surface survey talk target task taste template test text tone touch trace track transition treat
trigger turn type use value view voice walk watch weight work
""".split())
"""Words that name a thing as readily as they open an order: such a one tells nothing."""

_WORD = re.compile(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+")


def reads_as(term: str) -> str:
    """What a term reads as: an `act` or a `topic` where it is one bare word, `either` where that word is as much the one as
    the other, and `phrase` where it is several: those are orders nearly always, and in any language."""
    words = _WORD.findall(term)
    if len(words) != 1:
        return "phrase"
    word = words[0].lower()
    if len(word) < 2 or word in EITHER:                               # a letter stands for a term, and says nothing
        return "either"
    return "act" if word in VERBS else "topic"


def advice(ac: str) -> str | None:
    """A line for whoever wrote the attention chain, when every one of its foci is one bare word, none of them a verb and one
    at least a topic; None otherwise. The held term is left out: many a good chain ends on what is held. It knows English
    alone, takes a word it does not know for a topic, and refuses nothing."""
    from .render import parse_ac

    read = [reads_as(focus) for focus in parse_ac(ac)[0]]
    if not {"topic"} <= set(read) <= {"topic", "either"}:
        return None
    return (f"a word of advice on `{ac.strip()}`: its terms read as topics, and a chain of topics steers nobody. Make {IN_A_LINE}. "
            "If yours are orders already, leave them: this looks at English words alone.")
