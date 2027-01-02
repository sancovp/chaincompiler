"""What of a text is a chain, which of them is one, and what is wrong with a prompt's blocks (`chaincompiler.prompt`, DESIGN.md §14)."""
import pytest

from chaincompiler.prompt import chains_in, chains_wrong, faults


@pytest.mark.parametrize("line", ["[A] ⇒ [B] ⇒ |C|", "- `[A] ⇒ |C|`", "1. [Look at it] ⇒ |Say it|", "[ac:debug] ⇒ [cor:Debugger] ⇒ |Shipped|", "```rune\n[A] ⇒ |C|   # why\n```", "```rune\n🧭 ⇒ ⚖️ ⇒ Δ ⇒ |📜🧭|\n```"])
def test_a_chain_is_found_and_right(line):
    assert chains_in(line) and not chains_wrong(line)


@pytest.mark.parametrize("line", ["[A ⇒ [B] ⇒ |C|", "[A] [B] ⇒ |C|", "[A] ⇒ [B] stray ⇒ |C|", "[A] ⇒ [B]", "[A] ⇒ |C", "```rune\nA] ⇒ |C|\n```", "~~~rune\nlook ⇒ |C|\n~~~"])
def test_one_that_is_broken_is_told_with_its_line(line):
    (fault,) = chains_wrong("first\n" + line)
    assert f"line {3 if line[0] in '`~' else 2}, " in fault.is_ and "each step in its own brackets" in fault.mend


@pytest.mark.parametrize("line, mended", [("[FeelTheSoil] ⇒ [LookUnderTheLeaves ⇒ |SayWhatItLacks|", "[FeelTheSoil] ⇒ [LookUnderTheLeaves] ⇒ |SayWhatItLacks|"), ("[A] [B] ⇒ |C", "[A] ⇒ [B] ⇒ |C|"),
                                          ("[A] ⇒ [B]", "[A] ⇒ |B|")])
def test_it_is_mended_in_its_own_words_and_not_in_a_samples(line, mended):
    """Seen with a model: it gave the person the sample chain of our sentence as the right line."""
    (fault,) = chains_wrong(line)
    assert f"`{mended}`" in fault.mend and "LookAtIt" not in fault.mend and not chains_wrong(mended)

@pytest.mark.parametrize("line", ["[Note] this ⇒ that", "[[a-rule]] ⇒ y", "| a | b ⇒ c |", "see [a](b) ⇒ c", "```bash\n[ -f a ] ⇒ b\n```", "[a hard stretch ahead (⇒ rest first) · a known fault]", "a ⇒ b"])
def test_words_with_an_arrow_in_them_are_no_chain(line):
    assert not chains_in(line)


@pytest.mark.parametrize("blocks, says", [
    ([], "there is none"), ("x", "a list of blocks"), (["x"], "block 1 is 'x'"), ([{"role": "a cook"}], "block 1 has no `type`"), ([{"type": "Nope"}], "there is no such block; there are"),
    ([{"type": "Role"}], "`role`: field required"), ([{"type": "Role", "role": "x", "colour": "red"}], "`colour` means nothing there; it has `role`, `mission`"),
    ([{"type": "Template", "template": "{a} {b}", "values": {"a": 1}}], "nobody filled `{b}`"), ([{"type": "Template", "template": "{a"}], "its template cannot be read"),
    ([{"type": "Template", "template": "{a[x]}", "values": {"a": 1}}], "cannot be written"),
    ([{"type": "Text", "text": " "}], "Text says nothing"), ([{"type": "Section", "heading": "h", "body": "[A ⇒ |B|"}], "block 1, Section: line 2, '[A ⇒ |B|', is no chain"),
    ([{"type": "AttentionChain", "foci": ["Look at it]"], "held": "S"}], "holds a sign of a chain"), ([{"type": "AttentionChain", "foci": ["L"]}], "has nothing it comes to"),
    ([{"type": "Role", "role": "a cook."}], "`role` ends in a full stop"),
    ([{"type": "AttentionChain", "held": "S"}], "has no step; `foci`"), ([{"type": "SkillChain", "steps": [["ac", "de|bug"]], "goal": "G"}], "the step 'de|bug'"),
    ([{"type": "Group", "pieces": []}], "Group holds no block"), ([{"type": "Group", "pieces": [{"type": "Text", "text": ""}]}], "block 1, Group, piece 1, Text says nothing")])
def test_what_the_builder_lets_through_is_named_by_its_block(blocks, says):
    assert says in "; ".join(map(str, faults(blocks)))


def test_every_fault_is_told_at_once_and_a_right_prompt_has_none():
    assert len(faults([{"type": "Role"}, {"type": "Nope"}, {"type": "Text", "text": ""}])) == 3
    assert faults([{"type": "Role", "role": "a cook"}, {"type": "ChainOfReasoning", "name": "n", "foci": ["Taste"], "held": "Salt", "cues": {"Taste": "it is"}}, {"type": "Group", "pieces": [{"type": "Text", "text": "x"}]}]) == []
