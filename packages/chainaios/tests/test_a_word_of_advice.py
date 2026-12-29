"""A chain of topics is made as it was written, and said to be one (DESIGN.md §5, HOW A TERM IS WRITTEN)."""
from __future__ import annotations

import pytest
from click.testing import CliRunner

from accc import advice, forge, gate
from accc.acts import RIGHT, WRONG
from accc.cli import main

TOPICS = [WRONG.replace(" ⇒ [Place]", ""), "[Bicycle] ⇒ [Symptom] ⇒ [Cause] ⇒ |Price|", "[Actor] ⇒ [Incentives] ⇒ [Constraints] ⇒ |Effects|"]
SILENT = [RIGHT, "[Observe] ⇒ [Relate] ⇒ [Ground] ⇒ [Work] ⇒ [Prove] ⇒ |Update|", "[Exemplify] ⇒ [Forge] ⇒ [Gate] ⇒ |Constructed|",
          "[Task] ⇒ [Recall] ⇒ [Decide] ⇒ [Execute] ⇒ |Reward|", "[A] ⇒ [B] ⇒ |C|", "🫙 ⇒ 🗣 ⇒ |🧭|",
          "[TotalizingFrame] ⇒ [BoldCausalLeap] ⇒ [Entrapment] ⇒ |HauntedPresent|",               # moves of a style, named as nouns
          "[HefePruefen] ⇒ [WasserMessen] ⇒ |TeigWarmStellen|",                                    # orders in another language
          "[Question] ⇒ [Claim] ⇒ |Answer|"]                                                       # each word an order as well as a name


@pytest.mark.parametrize("chain", TOPICS)
def test_a_chain_of_topics_gets_a_word_and_is_no_violation(chain, tmp_path):
    assert "never" in advice(chain) and RIGHT in advice(chain)
    assert gate(forge("t", [RIGHT], db=str(tmp_path / "t.db")), chain) == ([], [])


@pytest.mark.parametrize("chain", SILENT)
def test_a_chain_that_may_be_of_orders_gets_none(chain):
    assert advice(chain) is None


def test_the_command_forges_it_all_the_same_and_says_so(tmp_path):
    file = tmp_path / "t.ac"
    file.write_text(f"{TOPICS[0]}\n{RIGHT}\n", encoding="utf-8")
    said = CliRunner().invoke(main, ["forge", "t", str(file), "--db", str(tmp_path / "t.db")])
    assert said.exit_code == 0 and "forged 't'" in said.output and said.output.count("a word of advice") == 1
