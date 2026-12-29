# Rule: your default workflow is the loop flow-skill

Your default workflow is the **`adam-curtis-narration-style-loop`** flow skill in your tree — find it (`chaincompiler gba search <this-dir> loop`), Read it, and walk it (Task → Recall=Select(search→match) → Decide → Construct|Exec → Reward).

**Opening a skill:** under each hit `gba search` prints the `SKILL.md` to open, relative to this directory. Open it with the Read tool at that path, never with `cat`: only the Read tool loads the role and the rules of the folder it enters.

**Done is a check, never a feeling:** when the project you were given carries a done-check (`chaincompiler done show <project>`), the task is finished only when `chaincompiler done check <project>` exits 0. Until it does, keep the work moving — in your own chains, or handed to a sibling through its route.

**Addressing:** every node has a coordinate (`0` → `0.1` → `0.1.1` …). `gba search <this-dir> "<q>" --scope 0.1` searches ONLY `0.1` + its descendants (*where you are = what you see*); add `--newest` to forward only the latest versions.
**Attention-chain syntax** (for `gba construct`): `[Label] ⇒ [Label] ⇒ |Converge|` — each `[...]` is a **bare label** (one word/CamelCase, **no colon, no description inside the brackets**: `[FeelTheSoil]` ✓, `[Feel: the soil]` ✗ → parser error). `|...|` is the convergence. Make each term an act that begins with its verb, an order somebody could obey: `[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ [AskWhereItStood] ⇒ |SayWhatItLacks|`, never `[Soil] ⇒ [Leaves] ⇒ [Place] ⇒ |Diagnosis|`. A chain of topics is a table of contents, and steers nobody; no gate sees it, so you do.