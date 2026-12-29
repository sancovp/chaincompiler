# The keeper — a trial piece: one thing, from a compiler nobody had to an agent a person talks to

It was made to try the way from end to end, and is no example of all that ChainCompiler does.

You say what has just happened: "I've poured my coffee". The keeper knows which ritual that begins, says its first step, waits
for you, says the next, and tells you when it is over. If it has no ritual for what you say, it writes the wish down.

From the keeper you can walk down: to the ritual, to the compiler that made the ritual, to the maker of such compilers.

```bash
bash examples/keeper/make.sh my-house
my-house/run-keeper
```

- `bash examples/keeper/make.sh my-house`: every floor below, in order; it asks no model
- `my-house/run-keeper`: from anywhere; Claude Code asks whether you trust its desk: yes

Then type: `I've poured my coffee`. The keeper can write in its own folder and on its desk, `my-house/desk`, and nowhere
else, so it cannot change its start command, its settings or a grant. It needs ChainCompiler installed (`./install.sh`) and Claude Code, signed in. The rituals
here are made up; put your own words in their place.

## The floors, each by one command

Each command runs in the new folder; `$from` is this one.

| | what is made | the command |
|---|---|---|
| 1 | a compiler of rituals | `chaincompiler compiler new $from/../compilers/ritual.toml --out compilers` |
| 2 | a compiler of rehearsals | `chaincompiler compiler new $from/compilers/rehearsal.toml --out compilers` |
| 3 | the maker of such compilers, and a third made by it | `chaincompiler compiler family led compilers/ritualcc compilers/rehearsalcc --out family` · `chaincompiler compiler new $from/compilers/handing-over.toml --family family/led.toml --out compilers` |
| 4 | a ritual | `chaincompiler compiler use compilers/ritualcc first-cup "[when:…] ⇒ [do:…] ⇒ \|…\|" --out skills` |
| 7 | who the keeper is | `personacc role $from/keeper.persona.json > keeper.role.md` |
| 5 · 6 · 10 | how it listens and how it decides, in the folder an agent becomes | `chaincompiler gba new house keeper -a "listen=[HearWhatTheySaid] ⇒ [AskWhatHasBegun] ⇒ \|NameTheRitual\|" … --persona-json … --role … --rules …` |
| 8 | its rituals, as one branch of its tree | `chaincompiler gba give keeper skills/first-cup … --under rituals` |
| 9 | one meeting, start to end | `sccc package hold-one-meeting "[ac:listen] ⇒ [cor:keeper] ⇒ [choice:rituals] ⇒ [ac:is-it-over] ⇒ \|Held\|" --skills keeper --out skills` · `chaincompiler gba give keeper skills/hold-one-meeting` |
| 11 | its memory | `chaincompiler aios choose keeper rituals` · `aios grade` · `aios gap`, which the keeper runs itself |
| 12 | the agent that makes what is missing, the compilers in its hands | `chaincompiler gba new workshop maker …` · `chaincompiler gba give maker compilers/ritualcc … --under compilers` |
| 14 | the view of its own parts | `chaincompiler parts $from/parts.json --out self` |
| 15 | a house to give away | `si-stamp ritual-house keeper --out given-away` |
| 16 | the start command, which works at its desk wherever you stand | `chaincompiler agent seat keeper --desk desk --scope project --project desk` |

**13, one more agent, is yours to allow.** This one reads a ritual before anybody is led through it. An agent makes another only when a person has granted it:

```bash
goldenreq --queue q.jsonl file mint-grant "$PWD/maker" --requester agent:maker
goldenreq --queue q.jsonl accept <the request it printed> --by <your name>
chaincompiler gba mint maker ritual-reader "read=[ReadEachStep] ⇒ [LookForOneNobodyCanDo] ⇒ |SayWhatToMend|" --persona-json <a persona>
chaincompiler gba give ritual-reader compilers/ritualcc --under compilers
```

## A ritual it doesn't have yet

What the keeper could not lead stands in `keeper/kb/gaps.md`. Write it as a chain, and give it:

```bash
chaincompiler compiler use compilers/ritualcc coming-home "[when:The door closes behind you] ⇒ [do:Put the phone down] ⇒ [do:Name one thing that stays outside] ⇒ |You are home|" --out skills
chaincompiler gba give keeper skills/coming-home --under rituals
```

To change one it has, make it again under its name and give it with `--again`.
