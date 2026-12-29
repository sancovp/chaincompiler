"""The gate holds a chain to the shape its language's examples show (DESIGN.md §3 · §4): a dropped or doubled arrow, an
end on an arrow, a line with no chain in it are refused, strict or not, and a chain of the examples' shape is not,
however it is laid out."""
from __future__ import annotations

from pathlib import Path
import re

import pytest

import accc
from accc.notation import SEED_LANGUAGES
from chaincompiler.forge import says

EXAMPLES = ["[Symptom] ⇒ [Scope] ⇒ |Severity|", "[Symptom] ⇒ [Repro] ⇒ |Localize|"]
MALFORMED = ["[Symptom] ⇒ [Scope] |Severity|", "[Symptom] [Scope] ⇒ |Severity|", "[Symptom] ⇒ ⇒ |Severity|",
             "⇒ [Symptom] ⇒ |Severity|", "[Symptom] ⇒ [Scope] ⇒", "[Symptom] ⇒ |Severity| ⇒ [Scope]",
             "[Symptom ⇒ |Severity|", "[Symptom] ⇒ [Scope]", "[Symptom] ⇒ |Severity", "|Severity|", "Symptom", "", "# a comment",
             "[Symptom] ⇒⇒ |Severity|", "[Symptom] ⇒→ |Severity|", "[Symptom] ⇒| |Severity|", "[Symptom] ⇒ |Severity||",
             "[Root Cause] ⇒ |Severity|", "[Root-Cause] ⇒ |Severity|", "[Étape] ⇒ |Severity|", "[2nd] ⇒ |Severity|"]


@pytest.mark.parametrize("strict", [False, True])
def test_a_malformed_chain_is_refused_whatever_the_corpus_holds(tmp_path, strict):
    for n, corpus in enumerate((EXAMPLES[:1], EXAMPLES)):                  # one example, and two
        language = accc.forge(f"t{n}", corpus, db=str(tmp_path / f"{n}.db"), strict=strict)
        assert [accc.gate(language, chain)[0] for chain in corpus] == [[]] * len(corpus)
        admitted = [chain for chain in MALFORMED if not accc.gate(language, chain)[0]]
        assert admitted == []
        assert all(says(v) for chain in MALFORMED for v in accc.gate(language, chain)[0])


def test_a_chain_left_out_of_its_corpus_is_admitted_by_the_shape_of_the_rest(tmp_path):
    corpora = [list(lines) for lines in SEED_LANGUAGES.values()]
    examples = Path(__file__).resolve().parents[1] / "examples"
    corpora += [[ln.strip() for ln in f.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
                for f in sorted(examples.glob("*.ac"))]
    tried = 0
    for c, lines in enumerate(corpora):
        for i, left_out in enumerate(lines if len(lines) > 2 else []):
            language = accc.forge(f"c{c}-{i}", lines[:i] + lines[i + 1:], db=str(tmp_path / "c.db"))
            assert accc.gate(language, left_out)[0] == [], left_out
            tried += 1
    assert tried >= 20


ARROW = re.compile(r"\s*(⇒|→|-\w+->|<\w+-|<\w+>)\s*")
RELATIONS = ["[A] <of- [B] ⇒ |C|", "[A] -feeds-> [B] ⇒ |C|", "[A] <meets> [B] ⇒ |C|", "[A] ⇒ [B] ⇒ |C|"]


def _corpora() -> list[list[str]]:
    examples = Path(__file__).resolve().parents[1] / "examples"
    files = [[ln.strip() for ln in f.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
             for f in sorted(examples.glob("*.ac"))]
    return [*(list(lines) for lines in SEED_LANGUAGES.values()), *files, RELATIONS]


def _layouts(chain: str) -> list[str]:
    """One chain, laid out in every way that is no part of it."""
    return [ARROW.sub(r"\1", chain), ARROW.sub(r" \1", chain), ARROW.sub(r"\1 ", chain), ARROW.sub(r"  \1  ", chain),
            ARROW.sub(r" \1\n", chain), ARROW.sub(r"\n\1 ", chain), f"# why (v2) [Wrong] ⇒ |Other|\n{chain}", f"{chain}\n# why",
            f"\n{chain}\n\n", f"  {chain}  \r\n", f"{chain}   # as Einstein would"]


def _broken(chain: str) -> list[str]:
    """One chain, broken in every place an arrow stands and at its ends."""
    at = [m.span() for m in ARROW.finditer(chain)]
    return [*(chain[:a] + " " + chain[b:] for a, b in at), *(chain[:b] + "⇒ " + chain[b:] for _, b in at),
            *(chain[:b].rstrip() + "⇒" + chain[b:] for _, b in at), chain[:at[-1][1]], chain[:at[-1][0]], f"{chain} ⇒",
            f"⇒ {chain}"]


@pytest.mark.parametrize("strict", [False, True])
def test_every_layout_of_a_chain_is_clean_and_compiled_the_same_and_every_break_of_it_refused(tmp_path, strict):
    tried = 0
    for c, corpus in enumerate(_corpora()):
        for examples in (corpus, corpus[:1]):
            language = accc.forge(f"c{c}-{len(examples)}", examples, db=str(tmp_path / "c.db"), strict=strict)
            for chain in examples:
                for laid in _layouts(chain):
                    assert accc.gate(language, laid)[0] == [], laid
                    assert accc.parse_ac(laid) == accc.parse_ac(chain), laid      # what `package` compiles
                for bad in _broken(chain):
                    assert accc.gate(language, bad)[0], bad
                    tried += 1
    assert tried > 300


def test_a_language_learns_nothing_of_how_its_examples_were_laid_out(tmp_path):
    chain = "[Goal] ⇒ [Fix] ⇒ |Done|"
    for n, laid in enumerate(_layouts(chain)):
        language = accc.forge(f"l{n}", [laid], db=str(tmp_path / "l.db"))
        assert accc.gate(language, chain)[0] == [] and accc.gate(language, laid)[0] == [], laid
        assert accc.gate(language, "[A] ⇒ [B] ⇒ [C] ⇒ [D] ⇒ |E|")[0] == []          # nor of how many terms they had


def test_a_corpus_gated_line_by_line_against_the_others_names_its_bad_line_alone(tmp_path):
    """What CompiloApe's forge does with its corpus: a language is forged from the other lines, a bad one among them."""
    lines = [*EXAMPLES, "[Symptom] ⇒ [Trace] ⇒ |Cause|", "[Broken ⇒ |"]
    refused = []
    for i, line in enumerate(lines):
        language = accc.forge(f"without-{i}", lines[:i] + lines[i + 1:], db=str(tmp_path / "c.db"))
        if accc.gate(language, line)[0]:
            refused.append(line)
    assert refused == ["[Broken ⇒ |"]


def test_the_forge_command_names_a_line_that_is_no_attention_chain_and_learns_nothing(tmp_path):
    from click.testing import CliRunner

    from accc.cli import main

    (tmp_path / "c.ac").write_text("# a corpus\n[Root Cause] ⇒ |Fix|\n", encoding="utf-8")
    run = CliRunner().invoke(main, ["forge", "t", str(tmp_path / "c.ac"), "--db", str(tmp_path / "c.db")])
    assert run.exit_code == 2 and "Root Cause" in run.output and "Traceback" not in run.output, run.output
    assert not (tmp_path / "c.db").exists()


def test_one_broken_example_leaves_the_others_their_shape(tmp_path):
    for n, broken in enumerate(("[D] [E] ⇒ |F|", "[Broken ⇒ |", "just words")):
        language = accc.forge(f"b{n}", ["[A] ⇒ [B] ⇒ |C|", broken], db=str(tmp_path / "b.db"))
        assert accc.gate(language, "[X] ⇒ [Y] ⇒ |Z|")[0] == []
        for bad in ("[A] ⇒ [B] |C|", "[A] ⇒ [B]", "[A] ⇒ ⇒ |C|", broken):
            assert accc.gate(language, bad)[0], (broken, bad)


def test_a_text_with_something_no_arrow_joins_is_compiled_by_no_door(tmp_path):
    """It read as its first chain alone, and what stood beside that was dropped without a word."""
    for bad in ("[A] ⇒ [B] |C|", "[A] ⇒ |C| then stop", "[A] [B] ⇒ |C|", "|C|", "[A] ⇒ |B|\n[C] ⇒ |D|"):
        with pytest.raises(ValueError, match="not an attention chain"):
            accc.package("t", bad, out_dir=str(tmp_path / "out"))
    assert not (tmp_path / "out").exists()
    assert accc.parse_ac("[A] ⇒ [B]") == (["A", "B"], None)                 # with no held term it is still a chain


@pytest.mark.parametrize("bad, says", [("[A] ⇒ |B| ⇒ |C|", "B.*C"), ("{[A] ⇒ [B]} ⇒ |C|", "no word"),
                                       ("${[A] ⇒ [B]} ⇒ |C|", "no word"), ("[A] ⇒ 📃 ⇒ |C|", "no word")])
def test_a_second_held_term_and_a_term_that_is_no_word_are_refused(tmp_path, bad, says):
    """The second held term was dropped without a word, and the parser's own object was written into the skill."""
    with pytest.raises(ValueError, match=says):
        accc.package("t", bad, out_dir=str(tmp_path / "out"))
    assert accc.gate(accc.forge("t", [bad], db=str(tmp_path / "t.db")), bad)[0] and not (tmp_path / "out").exists()


def test_a_chain_cut_off_at_its_arrow_is_not_completed_past_an_empty_or_a_comment_line(tmp_path):
    language = accc.forge("t", EXAMPLES, db=str(tmp_path / "t.db"))
    for between in ("\n\n", "\n# next\n"):
        assert accc.gate(language, f"[Symptom] ⇒ [Scope] ⇒{between}[Symptom] ⇒ |Severity|")[0], between
        assert accc.gate(language, f"[Symptom] ⇒ |Severity|{between}[Symptom] ⇒ |Severity|")[0] == [], between
    assert accc.gate(language, "[Symptom] ⇒ [Scope] ⇒\n|Severity|")[0] == []


def test_two_bad_lines_of_a_corpus_are_both_named_by_the_others(tmp_path):
    lines = [*EXAMPLES, "[X] ⇒ [Y] |Z|", "[P] [Q] ⇒ |R|"]
    for strict in (False, True):
        refused = [line for i, line in enumerate(lines)
                   if accc.gate(accc.forge(f"{strict}{i}", lines[:i] + lines[i + 1:], db=str(tmp_path / "c.db")), line)[0]]
        assert refused == lines[2:]


def test_a_notation_that_is_no_chain_is_held_to_its_rules_alone(tmp_path):
    from chaincompiler import forge, gate_language

    language = forge("k", "one", ["closed"], db=str(tmp_path / "k.db"))
    assert gate_language(language, "very closed")[0] == []
