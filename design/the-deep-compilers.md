# Compile a compiler, compile a metacompiler — the file a compiler is, what is made from it, and the family

REFERENCE DETAIL — READ when its topic is the active task; NOT deprecated, NOT skippable

Details `../DESIGN.md` §4 (the base's modules `compiler` and `family`) and §5 (the two compilers).

## The one idea

Every chain compiler does the same six things: it learns a language from example chains, holds a chain to it, reads the
language back, reads a chain into its parts, writes the parts as a skill, and writes the block that primes a model. What
one of them has of its own is its kind, how its chain is read and how it is written. So the six things are one class,
`ChainCompiler`, and what a compiler has of its own is one file, `compiler.toml`, that the class is filled with.

| | goes in | comes out |
|---|---|---|
| a compiler, run | a chain | a skill |
| **compile a compiler**, `chaincompiler compiler new` | a compiler's file | a compiler |
| **compile a metacompiler**, `chaincompiler compiler family` | two or more compilers | a family: the maker of the compilers that share what these share, asking only for the rest |

A family is used by the first command, `compiler new --family`, so the second command makes a narrower one of the first.
The class with nothing filled in is the widest family there is, and the first command alone is its maker.

## The file — `compiler.toml`

| key | what it says |
|---|---|
| `name` | the compiler's name: its package, its import and its command |
| `kind` | the short word its languages are kept under, as `ac` is accc's: the scope `<kind>:<language>` |
| `title` | what one of its chains is called, in words; in one word with hyphens, the `kind` a made skill's frontmatter states |
| `about` | what such a chain is, in a sentence or more: the opening of a made skill |
| `[parts]` | HOW IT IS READ: each part of the chain by its name, in the order `parse` gives them, and how it is written, a `*` where its words stand: `"[*]"` a focus, `"[do:*]"` a marked one, `"\|*\|"` a held term, `"*"` a term with no brackets; or a list of these. A part written in bars alone is one: its value is its words or nothing, and a chain that holds two is refused. Any other part is the list of its terms |
| `order` | the parts in the order a chain takes them, `+` after one that may come again, `?` after one that may be missing, `*` for both, `(` `)` and `\|` for a group and a choice: `"cue steps+ end"`. Left out, the examples alone say it |
| `one_word` | `true` where a term is one word of the Dense Rune-Chain and the whole chain is honeyc's to read, as accc's is; left out, a term is any words |
| `[writes]` | HOW IT IS WRITTEN: `description` and `block` are the compiler's to give; `body`, the skill's text, and `prime` are the base's where it gives none |
| `[examples]` | its languages, each a list of chains; the first language is the one its command and its trial use |
| `refuses` | chains it must not take, one at least: another kind's chain, or its own with something missing |
| `[also]` | further names under which a made package gives a function of its own, `parse = "parse_ac"` |

A text of `[writes]` is written as it is, but for what stands in braces: `{name}` the skill's name, `{chain}` the chain,
`{count}` how many terms it has, `{about}`, `{title}`, `{block}`, and each part by its name, a list joined by commas.
`{steps: → }` joins by what follows the colon, `{end? … }` is there only where the chain has that part, `{steps*…}` is
once for each of its terms, `{it}` the term and `{n}` its number. `{{` and `}}` are braces; inside a piece, where
two closing braces may as well end two pieces, `}}` is a brace after a `{{` of that same piece. `prime` has besides
`{language}`, `{grammar}` and `{rules}`, how many rules there are. A name that is none of these is refused when the file
is read, never when a chain is compiled.

## What `compiler new` does, in order

1. The file is read into a `ChainCompiler`; whatever is wrong with it is named, all of it at once.
2. THE TRIAL. In a store of its own that is gone afterwards: each language is forged from its examples; every example
   passes its gate and is written as a skill that Claude Code would load; every example with any one of its arrows taken
   out is refused; every chain of `refuses` is refused by every language. One that comes out otherwise is named, and
   nothing is written.
3. The package is written, whole or not at all, into a folder that must not be there: its build file, a README, its
   page `SKILL.md`, the compiler's file itself inside the package, its modules, its examples and its tests.
4. It says how to use it. A name is one thing's in an environment, so where a module, a package or a command of that name
   is installed already (`installed_as`), each is named with where it is, and the way given is one in which the made one
   answers: an environment of its own, in its own folder, or another name. In one environment only one of the two can
   answer, whether pip leaves both, as with accc, or takes the other away, as with corcc. Under the name of a package it stands on
   itself, honeyc's say, only another name helps.

The made package is a skill's folder too: its `SKILL.md` (`ChainCompiler.page`, frontmatter `kind: compiler`) says what the
compiler makes, how its chain is written, its examples, what it must refuse and the command that runs it, and ends with the
compiler's file, whole, in a fence longer than any run of backticks in it. A tree carries a skill's page and none of the
files beside it, so the page has to be enough: `read_spec` reads the compiler back from it, and `chaincompiler compiler use
<the page> <name> '<chain>'` compiles with it, as with a file or a made folder, nothing installed.

The made package holds no logic. Its modules bind the class's functions under the names accc's have: `forge`, `gate`,
`grammar`, `parse`, `block`, `package`, `prime` and `Language`; `notation` holds its examples, `SEED_LANGUAGES` and one
name for each, `<LANGUAGE>_<KIND>`; `cli` its command: `forge`, `gate`, `package`, `demo`. Its tests are the trial again.

A term of any words is learned as one word, so that a language learns the shape of its chains and never the grammar of
what is said in them, and a strict language pins whole terms. A made skill is an ordinary skill folder: it stands in a
skill chain as `[skill:<its name>]`, beside an attention chain's.

## What `compiler family` does, in order

1. It reads two or more compilers, each by its `compiler.toml` or a made package's folder.
2. It compares their files key by key, `[writes]` text by text and every other table whole, since the order of the parts
   and the examples of a language mean something only together. What stands in all of them and is the same is SHARED; all
   else each FILLS IN, and what not every one of them states is asked for as something that may be left out.
3. It refuses compilers that share nothing, and a family that does not give each of its members back, the same file, from
   what that member fills in.
4. It writes `<name>.toml`: the family's name, its members, what is shared and what is filled in; and `<name>-form.toml`,
   the blank form: each thing to fill in, with what the first member has there as a comment.

`compiler new <form> --family <name>.toml` puts the two together and goes on as above. A form that leaves out something
the family asks for is refused, and so is one that states a shared thing otherwise: each such thing is named with what
the family has and what the form says, which is the list of what keeps a compiler out of a family.

## A thing of any kind — `chaincompiler build`

The file has two halves: the thing, and what such a thing is.

| key | what it says |
|---|---|
| `name` | what this one is called: its skill's folder |
| `this` | the thing, in lines; what stands indented under a line is that part's |
| `like` | in place of `[kind]`: the file, or the made page, of another of the same kind, told from this file's folder |
| `[kind]` `title` · `about` | what one is called, in words, and what it is |
| `[kind.parts]` | each part by its name and how its line is written: `repair = "{name}: {crafts:, then }"`. A part that has parts of its own is a table: `line`, `parts` and `order` |
| `kind.order` | the parts in the order they come, as in a compiler's file. An order that takes two parts by turns, `(title step+)+`, is refused: which came under which would be lost, so the one is told as a part of the other |
| `kind.refuses` | texts that are no such thing, one at least |
| `kind.examples` | further texts it has to take; may be left out |
| `kind.held` | the blanks that name a skill, `repair.crafts`; an agent it is given to has to hold each |
| `[kind.writes]` | `description` and `page`, texts as a compiler's are, with `{name}`, `{title}`, `{about}`, `{text}` (the lines as they stand) and the parts. `{repair*…}` is once for each repair, and inside it the repair's own names are used, `{name}` its name and `{crafts*…}` its crafts |

In a line `{name}` is a blank for words, `{crafts:, then }` one for a list and what joins it, `{note? (mind: {note})}` a piece that may be
missing. Two blanks need something between them, and a line that would read otherwise once it is written again is refused. Where a line
fits two parts, it is the one the file names first, so a part that takes any words stands last.

`build` reads the file, tries the kind (its examples taken, what it must refuse refused), reads the thing and names every line that
does not fit, holds the page to what Claude Code loads, and only then writes: `<name>/SKILL.md`, over nothing but what it wrote itself.
With `--give` the agent holds it, in the place of one of the same kind that `build` gave it before; any other name the agent holds is
refused, and an agent somebody changed by hand, all before the first write. A mistake in the thing is told by its line in the file.

It is no maker of chain compilers: those are made by `compiler new`, from a file of their own form.

## The compilers that stand as files — `examples/compilers/`

| file | what it is |
|---|---|
| `ritual.toml` | a ritual: what begins it, its steps, what ends it. Made into a skill, an agent leads a person through it one step at a time and calls it done only once they have come to its end |
| `accc.toml` | accc's own: its kind, its foci and held term, its attention block, its three seed languages |
| `corcc.toml` | corcc's, as far as a file says it: its chain and its skill for a persona whose moves have no cue phrases |
| `review.toml` | a review: what is asked of a thing, one question after another, and the verdict |

**accc made again.** The compiler made from `accc.toml` passes accc's own tests, and corcc's and sccc's pass on it. It is
made three ways and the same each time: from its file, from a family it is a member of, and from the family of corcc and
the review, of which it is none, with a form that states the rest. What the family of corcc and the review
gives it is how a chain is read, its parts and that a term is one word; how it is written comes from accc's form alone,
since those two write no text alike and texts are compared whole. In the family of accc and corcc the attention block and
the kind are shared as well: corcc's skill holds accc's block word for word. What the made one does otherwise than accc:

- a refusal names the compiler's own title and forms, in other words than accc's;
- its command has `gate` and `package` besides `forge` and `demo`, its `demo` is the general one, and its help says
  things in other words;
- it has no module `accc.forge`, and `accc.render` holds the functions alone: `parse_ac` and `attention_block`, with
  `parse` and `block`, and neither `FOCUS` nor anything else accc's has; `accc.cli` holds the command alone;
- it has no `accc.acts`: neither the rule on how a term is written, but in its prime, nor the word of advice;
- the chain has another name as an argument: accc's `gate`, `package`, `attention_block` and `parse_ac` call it `ac`; the
  made one's `gate` calls it `text`, the other three `chain`;
- `parse_ac` gives a pair whose two have names, `foci` and `held`; it equals accc's plain pair;
- it gives three names more: `COMPILER`, `parse` and `block`;
- it is version 0.1.0 of a package `accc`, where accc is `chaincompiler-accc` at ChainCompiler's own version; it asks for
  `chaincompiler` of its maker's version or later, and accc for that very version; it brings no licence file, and its
  examples are its three languages'.

Installed beside accc it does not answer at all: accc's module is found first, and its command runs accc's code. `compiler
new` says so when it is made. In an environment of its own it answers.

And the made accc does not take accc's place for a caller who imports `accc.forge`, or anything but the two functions from
`accc.render`, or who gives the chain by name as `ac`.

**What a file does not say** is what looks beyond the chain: sccc finds each step's skill on disk and writes its options,
and corcc writes the phrases a move is known by, which stand in the persona and not in its chain. Those stay code.
