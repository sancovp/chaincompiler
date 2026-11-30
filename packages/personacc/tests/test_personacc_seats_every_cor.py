"""A bundle of several CoRs seats every one of them: the first as the agent's own, each further one as a branch of
its own (DESIGN.md §6)."""
from __future__ import annotations

from corcc import cor_chain
from corcc.notation import EINSTEIN, FEYNMAN

import personacc as pc
from personacc import PersonaBundle


def _two() -> PersonaBundle:
    return PersonaBundle(name="Physicists", blocks=(), acs=(cor_chain(EINSTEIN), cor_chain(FEYNMAN)),
                         cors=(EINSTEIN, FEYNMAN), blurb="two ways of doing physics")


def test_seat_names_every_further_cor():
    kw = pc.seat(_two())
    assert kw["persona"] is EINSTEIN
    assert kw["seats"] == [FEYNMAN]


def test_an_agent_made_from_the_bundle_holds_both_personas_each_in_its_own_branch(tmp_path):
    from chainaios.gba import check_gba, make_gba
    g = make_gba("physics", tmp_path / "aios", **pc.seat(_two()))
    assert g.closed is True and g.report["seats"] == [FEYNMAN.name]
    assert EINSTEIN.name in g.claude_md.read_text()                    # the first CoR is the agent's own role
    lords = [p for p in g.root.rglob("CLAUDE.md") if p.parent != g.root]
    assert len(lords) == 1, "the second CoR was not seated as a branch of its own"
    lord = lords[0].read_text()
    assert FEYNMAN.name in lord and " → ".join(m.name for m in FEYNMAN.moves) in lord
    assert EINSTEIN.name not in lord
    assert check_gba(g.root)["closed"] is True
