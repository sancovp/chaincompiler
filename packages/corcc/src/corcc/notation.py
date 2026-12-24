"""CoR personas: ordered reasoning MOVES with cue-markers.

A CoR (Chain of Reasoning) is the OUTER half of a persona. Unlike an attention
chain (inner, silent, a template for a section/thinking), a CoR is something the
model MUST SAY, as a paragraph. Because it is spoken, a reader can gauge it: if
the emitted prose performs the required moves IN ORDER, the persona is intact; if
it skips or scrambles them, the persona has melted. The program's own gauge,
`corcc.lint`, reads a CoR written in the chain notation and never the prose.

Each persona is an ordered tuple of Moves. Each Move carries cue-markers — the
surface phrases that count as evidence the move was performed. The LAST move is
the convergence (the held conclusion the paragraph must reach).
"""
from __future__ import annotations

from dataclasses import dataclass

from chaincompiler.syntax import ChainOfReasoning   # APE's one chain-of-reasoning type, routed through CC


@dataclass(frozen=True)
class Move:
    name: str
    cues: tuple[str, ...]

    def __post_init__(self) -> None:
        # a one-phrase tuple written without its comma is a bare string, whose first letter would become the cue
        if isinstance(self.cues, str):
            raise TypeError(f"Move {self.name!r}: cues is the string {self.cues!r}, not a tuple of cue phrases — "
                            f"write ({self.cues!r},)")
        object.__setattr__(self, "cues", tuple(self.cues))


@dataclass(frozen=True)
class PersonaSpec:
    """A chain of reasoning as corcc compiles it: its moves in order, each with its cue phrases, the last the held
    convergence; a blurb; and the decision it ends in, the held move's name when none is given. It is APE's one
    chain-of-reasoning type (`as_cor`, `from_cor`), every cue phrase kept both ways."""
    name: str
    moves: tuple[Move, ...]          # ordered; last move = the held convergence
    blurb: str = ""
    decision: str = ""

    def __post_init__(self) -> None:
        if not self.decision and self.moves:
            object.__setattr__(self, "decision", self.moves[-1].name)

    @property
    def held(self) -> Move:
        return self.moves[-1]

    def as_cor(self) -> ChainOfReasoning:
        """This chain of reasoning as APE's chain-of-reasoning type, its cues a list aligned to its moves, so two moves
        of one name each keep their own."""
        cor = ChainOfReasoning.from_moves(self.name, [(m.name, m.cues) for m in self.moves], blurb=self.blurb,
                                          decision=self.decision)
        return cor.model_copy(update={"cues": [list(m.cues) for m in self.moves]}) if cor.cues else cor

    @classmethod
    def from_cor(cls, cor: ChainOfReasoning) -> "PersonaSpec":
        """A chain of reasoning read from APE's chain-of-reasoning type: cues given as a list are read by each move's
        place, cues given by name through APE's own `moves`."""
        moves = cor.moves()
        if isinstance(cor.cues, list):
            given = list(cor.cues) + [()] * (len(moves) - len(cor.cues))
            moves = [(name, (cues,) if isinstance(cues, str) else tuple(cues or ())) for (name, _), cues in zip(moves, given)]
        return cls(name=cor.name, moves=tuple(Move(n, c) for n, c in moves), blurb=cor.blurb, decision=cor.decision)


# ── THE DEFAULT persona: the agent IS the bandit ────────────────────────────
# Einstein/Feynman below are *flavors* — each is a single proven chain, i.e. a
# ChainConstruct OUTPUT. The DEFAULT persona is the thing that sits ABOVE the
# flavors and decides whether to construct one at all: the ChainSelector. Given a
# task it picks an arm —
#     ChainSelect    (exploit): reuse a proven / "golden" chain
#     ChainConstruct (explore): assemble a NEW chain
# This is compoctopus's `router.py` Bandit (Link→Chain→Compiler→Bandit) rendered
# as a CoR: in ChainCompiler the LLM, shaped by the gate, IS the selector — so the
# bandit policy is a persona the model reads and performs, not a separate engine.
BANDIT = PersonaSpec(
    name="BanditChain",
    blurb="frame the task, recall a proven chain, choose exploit (select) vs explore (construct), execute it, record the reward",
    moves=(
        Move("Task", ("the task is", "what's being asked", "given the task",
                      "the goal here", "what I need to do")),
        Move("Recall", ("have I done this", "a proven chain", "golden chain",
                        "already have one", "seen this before", "in the registry")),
        Move("Decide", ("exploit", "reuse the existing", "explore", "no chain exists yet",
                        "reward is high enough", "construct a new", "select vs construct",
                        "so I'll select", "so I'll construct")),
        Move("Execute", ("run the chain", "execute it", "apply it", "run it on", "now I run")),
        Move("Reward", ("the result is", "which worked", "record the reward",
                        "update the golden", "so the outcome", "the answer is")),
    ),
)


# The worked example: think like Einstein.
EINSTEIN = PersonaSpec(
    name="ThinkLikeEinstein",
    blurb="fix the invariant, run a thought experiment, strip to simplest form, reframe the question",
    moves=(
        Move("Invariants", ("invariant", "stays fixed", "regardless of frame",
                            "holds in every frame", "what cannot change")),
        Move("ThoughtExperiment", ("imagine", "suppose", "thought experiment",
                                   "ride alongside", "gedanken", "picture")),
        Move("Simplicity", ("simplest", "strip", "essence", "as simple as possible", "bare")),
        Move("Reframe", ("reframe", "the real question", "actually about",
                         "so the question becomes", "reframes")),
    ),
)

# A second persona, to show CORCC mints languages, not one hard-coded shape.
FEYNMAN = PersonaSpec(
    name="ThinkLikeFeynman",
    blurb="restate plainly, give a concrete example, find where it breaks, then explain simply",
    moves=(
        Move("Plainly", ("in plain terms", "put simply", "what this really says")),
        Move("ConcreteExample", ("for example", "concretely", "take a case", "imagine a")),
        Move("WhereItBreaks", ("breaks down", "fails when", "the catch", "where it goes wrong")),
        Move("ExplainSimply", ("so simply put", "the punchline", "bottom line", "in short")),
    ),
)

# DEFAULT = the selector; the flavors are what it constructs.
DEFAULT = BANDIT
SEED_PERSONAS = {p.name: p for p in (BANDIT, EINSTEIN, FEYNMAN)}
