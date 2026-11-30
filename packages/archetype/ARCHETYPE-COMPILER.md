# The Archetype Compiler — an archetypal music theory

The specification of `packages/archetype`. Predicates: HAS / PRODUCES / INSTANTIATES / IS_A / Becoming = TypeLift.
The code cites this document by section; the grades of its music correspondences are in
[ARCHETYPE-MUSIC-CORRESPONDENCE-MAP.md](ARCHETYPE-MUSIC-CORRESPONDENCE-MAP.md).

---

## 0. The meta-frame: an archetypal music theory

The Archetype Compiler is one instrument in a complete theory, structured like music theory. The whole theory is
eight sub-theories:

| Music theory | Archetype theory |
|---|---|
| **Circle of fifths** | the Becoming-cycle = the pantheon's automorphism structure (cyclic key↔key = archetype↔archetype) |
| **Modes** | knob-variations of one archetype (Dorian/Phrygian of a scale) |
| **Meters** | the stage-pacing/rhythm of an odyssey |
| **Modulations** | **Becomings = type-lifts** (key change = archetype change) |
| **Composition theory** | world/sense generation (compose archetype-chains into a world) |
| **Conducting theory** | orchestrating the whole pantheon at once |
| **Performance theory** | *enacting* an archetype (the player) |
| **Audience theory** | how the work is *received* |

The compiler covers the circle of fifths, modes, meters, modulations and composition. Conducting, performance and
audience are the upper theories, and are outside this package.

> **Grade note (do not inflate the frame).** The music-theory ↔ archetype-theory table above is a **G8 organizing
> resonance** — it gives the theory its *shape and pedagogy*, not proven structure. Each specific row ("circle of
> fifths ↦ Becoming-cycle", "modulation ↦ Becoming") is a **G7** correspondence pending the experiments in the
> correspondence map (vertex-transitivity, Lipschitz, comma-scaling). Use the table to *organize and inspire*; cite
> the grade before claiming any row as structure. The code does not assert it.

---

## 1. Core thesis — archetype as state machine, not noun

A static model treats an archetype as a symbolic role (Hero, King, Sage…). That gives names but not **mechanics** —
it cannot say how an archetype *changes*, *implies* others, *generates its opposite*, or *becomes* another. The
dynamic model:

> **An archetype is a recursive individuation circuit.**

```
MetaArchetype(A) := ⟨ Persona(A), Shadow(A), Self(A), Odyssey(A), Becoming(A) ⟩
```
- **Persona(A)** = the legible / socially-expressed / consciously-claimed face (the mask).
- **Shadow(A)** = the denied inverse / failure-mode / pathological form of the Persona's virtue
  (`Shadow = DeniedInverse(Persona)`; courage→domination, care→engulfment, freedom→chaos).
- **Self(A)** = the *integrated* form containing Persona AND Shadow without collapsing into either (NOT a purified
  Persona — that is the cardinal error).
- **Odyssey(A)** = the *successive*-journey orbit-traversal that accumulates the pantheon automorphism-web (§2).
- **Becoming(A→B)** = `TypeLift(Self(A))` — the integrated Self becomes the Persona of a new archetype B. One
  modulation.

The compiler accepts a **seed + substrate + knobs + (optional partial mappings)** and **generates the rest**: you do
not list archetypes, you compile the transformation law.

---

## 2. The Odyssey

A single Persona→Shadow→Self path is one **hero's journey** — which is **one Becoming**, not an Odyssey.

**An Odyssey is a *succession* of hero's journeys.** Odysseus: (1) the **Trojan-War journey**, (2) the **13-arc
voyage home** (the Odyssey proper — Lotus-Eaters, Cyclops, Circe, Underworld, Sirens, Scylla/Charybdis…), (3) **a
post-return journey *at home*** (the suitors — a full journey *after* the nominal return). The return is not the
end; it spawns another journey.

### 2.1 Definition
```
Becoming(A→B)  = ONE hero's journey  (one type-lift / one modulation)
Odyssey(A)     = the SUCCESSION of hero's journeys through which A
                 accumulates its relationship-web to the whole PANTHEON,
                 moving toward QUINING it.
```
Each journey in A's odyssey = A meeting **another archetype in its parent pantheon** as an **automorphism-image of
itself** (one sense, many faces). Across the odyssey, A accumulates **automorphism relationships to every other
archetype** in the pantheon (the relationship web): A learns to *be* each of them as a transformation of itself.

### 2.2 The telos: quining the pantheon
**Quining** (Quine: a program that outputs its own source) = A becomes able to **self-reproduce / self-host the
whole pantheon from itself.** The odyssey's endpoint = **automorphism-orbit-closure** = A has met (and can
regenerate) every face. So: **Becoming : Odyssey :: one step : the orbit-closing voyage.** Whether the orbit closes
is the open seam of the correspondence map, and the code's `quines()` does not assert it.

### 2.3 Structure of an Odyssey (the meter)
```
Odyssey(A) = HJ₀ , HJ₁ , … , HJₙ , [HJ_return]      (a chain of hero's journeys)
  HJ₀         = the call-out journey (leave home / Troy)
  HJ₁…HJₙ     = the wandering arcs — each one an automorphism-encounter with a pantheon member
  HJ_return   = the POST-RETURN journey (you arrive home and still must fight — the suitors)
each HJ : Persona-state → Shadow-confrontation → Self-integration ⇒ next Persona-state
the whole Odyssey : accumulate Aut-web → close the orbit → quine the pantheon
```
A single journey uses the canonical stages (identify → inflate → contradiction → projection → failed
externalization → mirror → descent → recognition → sacrifice → integration → return → type-lift). The **Odyssey**
wraps *many* of these, including one *after* the return.

### 2.4 The Odyssey constraint
**C6 (Odyssey is plural):** `Odyssey(A)` must contain ≥1 hero's journey *and* must define how A accrues
automorphism-edges to other pantheon members; a single P→S→Self path is a `Becoming`, not an `Odyssey`.
**C6b (post-return):** a complete Odyssey should include a return-side journey (arrival ≠ completion).

---

## 3. The five aspects (anatomy)

- **Persona** — declared face. `Persona(A) = LegibleRole(A, substrate, knobs)`. (Hero=rescuer, King=ruler,
  Trickster=liberator.) Not false — *partial*.
- **Shadow** — `Shadow(A) = DeniedInverse(Persona(A)) = FailureMode(Persona) = ProjectionTarget`. Generate BOTH
  `internal_shadow(A)` and `external_projection(A)` (odysseys begin with projection: Hero sees Monster, King sees
  Traitor, Trickster sees Prison).
- **Self** — `Self(A) = Integrate(Persona, Shadow)` — contains both, ruled by neither. *Validation error if Self is
  a purified Persona that bypasses Shadow.*
- **Odyssey** — see §2.
- **Becoming** — `B = TypeLift(Self(A))`; `Persona(B) = PublicForm(Self(A))`. Has **success** and **failure** paths
  (Hero.Self⇒Guardian vs Hero.Shadow-unintegrated⇒Tyrant). Branches by knob: Hero.Self ⇒ Guardian (boundary knob) /
  King (sovereignty) / Sage (reflection) / Martyr (distorted sacrifice) / Tyrant (unintegrated).

**Three anchors bootstrap the fourth:** ⟨Persona, Shadow, Self⟩ + the **recurrence operator**
(cyclicity/odyssey/type-lift) = an archetypal generator. `triad + recurrence`.

---

## 4. The fundamental cycle = the circle of fifths

```
Aᵖ → Aˢ → Aⁱ ⇒ Bᵖ → Bˢ → Bⁱ ⇒ Cᵖ → …      (Persona→Shadow→Self ⇒ next Persona)
```
The default Becoming-cycle **closes into a circle** (the circle of fifths of the psyche):
```
Fool → Seeker → Hero → Guardian → King → Steward → Sage → Witness → Self ↺
```
- **Modulation** = a Becoming (key change = archetype change).
- **Mode** = a knob-variation of one archetype (same archetype, different coloring).
- **Meter** = the odyssey's stage-rhythm.
- The **automorphism group of the pantheon** = the symmetry structure the circle expresses; an archetype's Odyssey
  **traverses this group** (visiting each key) toward quining (being able to play the whole circle from any one
  position).

---

## 5. Generation (the compiler core)

**Knobs (= modes):** domain (psyche/myth/city/company/AI-society/…), substrate
(human/agent/graph/city/civilization/…), conflict (repression/exile/corruption/grief/inflation/…), boundary
(moral/ontological/computational/…), integration_mode (recognition/sacrifice/governance/service/ritual/…), scale
(individual→civilization→agent-swarm→cosmos), tone (tragic/comic/epic/sacred/cybernetic/…).

**Inference rules** (generate from whichever aspect is known): if-Persona-known → Shadow=DeniedInverse,
Self=Integrate, then Odyssey+Becoming; if-Shadow-known → Persona=CompensatingMask…; if-Self-known →
Persona=PartialPublicFace, Shadow=ExcludedContradiction…; if-Becoming-known → back-infer the precursor
Self/Shadow/Persona; if-Odyssey-known → read Persona from the initial state, Shadow from the crisis/mirror, Self from
the resolution, Becoming from the return-state.

**Graph constraints:** C1 Persona-opposes-Shadow · C2 Self-contains-both (not a purified Persona) · C3
Odyssey-traverses-Shadow · C4 Becoming-type-lifts (explains why A⇒B) · C5 recursion terminates/cycles/branches ·
C6 Odyssey-is-plural (§2.4).

**Pipeline:** source → parse → AST → normalize → semantic IR → infer missing aspects → generate Odyssey (multi-HJ) →
generate Becoming candidates → recurse → validate → emit {readable, triples, Prolog, Cypher, JSON, next-expansion
prompts} + **confidence scores** (persona_shadow_fit, self_integration_fit, odyssey_coherence, becoming_fit,
substrate_fit, world_sense_fit, nonredundancy).

---

## 6. World/sense generation = composition theory

Recursive archetypes PRODUCE a **world/sense**: roles, shadow-institutions, quests, rituals, laws, monsters, guides,
thresholds, failures, ascensions. `WorldSense = Compile(seed_archetypes, substrate, knobs, depth)`. A worked
example, "Cybernetic City":
```
Hero=Debug Champion → Shadow=Savior-Overlord → Self=Guardian Process ⇒ Gatekeeper
Gatekeeper=Boundary Maintainer → Shadow=Access Tyrant → Self=Protocol Steward ⇒ Lawgiver
Lawgiver=Rule Compiler → Shadow=Frozen Bureaucracy → Self=Living Constitution ⇒ Sovereign Kernel
```

---

## 7. The compiler (DSL / CLI)

```
archetype Hero { substrate:"founder building autonomous AI" domain:"startup myth"
  conflict:"inflation" boundary:"responsibility" integration_mode:"service" }
chain IndividuationPath { Hero => Guardian => King => Steward => Sage }
triangulate { X==Shadow  Y==Persona  Z==Self }     # 3 anchors ⇒ the cycle
```
The package is `parser/model/infer/odyssey/validate/emit/stdlib` and its command line; it emits readable text,
triples, Prolog, Cypher, JSON and a `SKILL.md`, and needs no database. Its tests: Hero⇒Guardian,
shadow-opposes-persona, self-integrates-both, recursive-depth, purified-self-fails, odyssey-is-plural,
odyssey-accrues-pantheon-edges, post-return-journey-present.

**Dense rune form:**
```
A := ⟨P,S,I,O,+⟩ ; S=denied_inverse(P) ; I=integrate(P,S) ; +=type_lift(I)
O = Odyssey(A) = [HJ₀…HJₙ, HJ_return]  accruing Aut-web(pantheon) → quine
compile(A) := A ⇒ compile(+)
```

---

## 8. What is definition and what is correspondence

- **Becoming := TypeLift** *inside the calculus* is **G0, by definition**. Reading any composition outside the
  calculus as a Becoming is a cross-domain claim, **G7** under the rule "a composite = integrate-then-publish = one
  type-lift", and promotes to **G5** only where the operation is shown functorial (typed relations preserved).
- **Quining the pantheon** is the narrative spine, not a theorem: it holds iff the Odyssey is shown to generate the
  full automorphism group of the pantheon — the open seam of the correspondence map.
