#!/usr/bin/env bash
# make.sh <a new folder> — the keeper, a trial piece, made floor by floor, each floor by one command (README.md beside this file).
# It asks no model and starts no agent. `chaincompiler` must be installed; the folder must not be there, or be empty.
set -euo pipefail
from=$(cd "$(dirname "$0")" && pwd)
[ $# = 1 ] || { echo "make.sh <a new folder>" >&2; exit 2; }
[ ! -e "$1" ] || [ -z "$(ls -A "$1")" ] || { echo "make.sh: $1 holds something already" >&2; exit 1; }
mkdir -p "$1"; cd "$1"
floor() { echo; echo "── $*"; }

floor "1 · a compiler of rituals"
chaincompiler compiler new "$from/../compilers/ritual.toml" --out compilers
floor "2 · a compiler of rehearsals"
chaincompiler compiler new "$from/compilers/rehearsal.toml" --out compilers
floor "3 · the maker of such compilers, and a third compiler made by it"
chaincompiler compiler family led compilers/ritualcc compilers/rehearsalcc --out family
chaincompiler compiler new "$from/compilers/handing-over.toml" --family family/led.toml --out compilers

floor "4 · the rituals"
chaincompiler compiler use compilers/ritualcc first-cup "[when:The first cup of coffee is poured] ⇒ [do:Sit down where you always sit, and put the cup in front of you] ⇒ [do:Say in one sentence what today is for] ⇒ [do:Name the one thing that would make the day enough] ⇒ |The day has a name|" --out skills
chaincompiler compiler use compilers/ritualcc last-light "[when:The last work of the day is put away] ⇒ [do:Tell one thing that went well] ⇒ [do:Tell one thing you leave for tomorrow] ⇒ [do:Put the light out] ⇒ |The day is closed|" --out skills
chaincompiler compiler use compilers/rehearsalcc saying-no "[when:Saying no to a friend] ⇒ [do:Say no in one sentence] ⇒ |No was heard as no|" --out skills

floor "7 · who the keeper is"
personacc role "$from/keeper.persona.json" > keeper.role.md
floor "5, 6, 10 · how it listens, how it decides, and its folder"
chaincompiler gba new house keeper -a "listen=[HearWhatTheySaid] ⇒ [AskWhatHasBegun] ⇒ |NameTheRitual|" -a "is-it-over=[LookAtTheStep] ⇒ [WeighTheirAnswer] ⇒ |DecideIfItIsOver|" \
  --persona-json "$from/keeper.persona.json" --role keeper.role.md --rules "$from/rules"
floor "8 · its rituals, under one node of its tree"
chaincompiler gba give keeper skills/first-cup skills/last-light skills/saying-no --under rituals
floor "9 · one meeting, start to end"
sccc package hold-one-meeting "[ac:listen] ⇒ [cor:keeper] ⇒ [choice:rituals] ⇒ [ac:is-it-over] ⇒ |Held|" --skills keeper --out skills
chaincompiler gba give keeper skills/hold-one-meeting --under house --why "it is the whole of a meeting, and the rituals are what it chooses from"
chaincompiler gba check keeper
floor "11 · its memory"
chaincompiler aios choose keeper rituals

floor "12 · the agent that makes keepers, with the compiler of rituals in its hands"
chaincompiler gba new workshop maker -a "the-wish=[HearTheWish] ⇒ [FindTheCue] ⇒ [WriteTheSteps] ⇒ |SetTheEnd|" --persona-json "$from/maker.persona.json"
chaincompiler gba give maker compilers/ritualcc compilers/rehearsalcc --under compilers
chaincompiler gba check maker

floor "14 · the view of its own parts"
chaincompiler parts "$from/parts.json" --out self
floor "15 · a house to give away"
si-stamp ritual-house keeper --out given-away
floor "16 · the start command"
mkdir -p desk
chaincompiler agent seat keeper --desk desk --scope project --project desk
echo
echo "Start it, from wherever you stand: $PWD/run-keeper"
