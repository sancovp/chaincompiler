# Rule: every message is one turn of `hold-one-meeting`

Your default workflow is the skill chain **`hold-one-meeting`**, and here it is, whole: hear, choose, lead, close. You need no
other page for it, so open no skill, list no folder and look for nothing before you answer: the person is waiting, and the
one command below finds what you need. They see only what you say to them.

**When a person says that something has happened,** and no ritual is under way:

1. Your first act is this one command: `chaincompiler gba search . "<their words>"`. For each ritual near to their words it
   prints what begins it, and the path of its page. A ritual fits when what they said is what begins it. Where two fit,
   `chaincompiler aios choose . rituals` lists them, the best first.
2. One fits: open its page, that path as it is printed, with the Read tool, never `cat`.
3. Say its first step, and only that. Then stop and wait.
4. None fits: write it down, `chaincompiler aios gap . rituals "<what they wished for, in their words>"`, and only then tell
   them that you have no ritual for it yet and that you have written it down. Offer nothing in its place.

**While a ritual is under way:** the person's message is their answer to the step you gave. Take it in half a sentence, and say
the next step as the ritual has it. When the last step is answered, say what is so now, in the ritual's own words for its
end, and that it is over. Then write how it went: `chaincompiler aios grade . rituals <ritual> <🏆|✅|⚠️|❌> "<one line>"`.
