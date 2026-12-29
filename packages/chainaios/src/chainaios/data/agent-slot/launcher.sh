#!/bin/sh
# run-{{NAME}} — starts the agent {{NAME}} with its AIOS loaded. Written beside the agent's folder by
# `chaincompiler agent seat`; every path it uses is found from where this file really sits, a link to it followed.
#
#   run-{{NAME}} [claude arguments ...]
#
# The project it works in, where its commands may write, is the folder CHAINCOMPILER_PROJECT names, else the desk it was
# seated with, wherever you stand, else the folder you start it from. A folder that holds the agent's own home is refused:
# this file, its settings and the grants of what it may do stand there. CHAINCOMPILER_LOGIN_TO names an address other than
# Anthropic's own that your login may go to. Every argument is passed on to `claude` (`-p "<task>"` runs it headless; a bare prompt starts it with that prompt).
self=$0
while [ -L "$self" ]; do
  link=$(readlink -- "$self")
  case $link in /*) self=$link ;; *) self=$(dirname -- "$self")/$link ;; esac
done
here=$(CDPATH= cd -- "$(dirname -- "$self")" && pwd)
name={{NAME}}
project=${CHAINCOMPILER_PROJECT:-}
[ -n "$project" ] || project="{{DESK}}"
if [ ! -d "$project" ]; then
  echo "run-$name: the folder it is to work in is not there: $project" >&2
  exit 1
fi
project=$(CDPATH= cd -- "$project" && pwd) || exit 1
real=$(CDPATH= cd -- "$here" && pwd -P) || exit 1
above=$real                                   # the folders really above it, not those above a link to it
while :; do                                   # the same folder by any name, a link or other capitals, is the same folder
  if [ "$above" -ef "$project" ]; then
    echo "run-$name: $project cannot be the folder it works in, since the agent's own home is in it, $here, and it could" \
      "write its own settings and grants there. Start it from another folder, name one with CHAINCOMPILER_PROJECT=<folder>, or give it one for good:" \
      "chaincompiler agent seat $here/$name --desk <folder>" >&2
    exit 1
  fi
  [ "$above" != / ] || break
  above=$(dirname -- "$above")
done
# a person who stands elsewhere is told where it works; whoever names a folder, as every call does, knows it already
if [ -z "${CHAINCOMPILER_PROJECT:-}" ] && ! [ . -ef "$project" ]; then
  stands=$(pwd -P)
  case $real/ in
    "${stands%/}"/*) echo "run-$name: works at its desk, $project" >&2 ;;       # it cannot work in a folder that holds it
    *) typed=$(printf '%s\n' "$0" | sed "s/'/'\\\\''/g")           # quoted, and by env, so that every shell takes it as it is said
       echo "run-$name: works at its desk, $project; to work here: env CHAINCOMPILER_PROJECT=. '$typed'" >&2 ;;
  esac
fi
if [ -d "$here/.$name.venv/bin" ]; then
  PATH="$here/.$name.venv/bin:$PATH"
  export PATH
elif [ -d "$here/.$name.tools" ]; then
  # the commands of the environment it was seated from, last: they stand in for nothing that is on the PATH already
  PATH="$PATH:$here/.$name.tools"
  export PATH
fi
# Before Claude Code starts here: would it send your login, or a key, to an address that is not its own, or take settings that nobody
# admitted? The ChainCompiler that seated the agent is asked, by the Python and the folders of code it ran from, and no other: one that
# is on the PATH may be older, or not yours. Python is kept from looking anywhere else for it (`-I`), and of the folders of code it takes
# ChainCompiler's own packages first and anything else last, so that what else lies there stands in for nothing this Python has.
seated_python="{{PYTHON}}"
seated_code="{{CODE}}"
asks() {
  "$seated_python" -I -c '{{ASK}}' "$seated_code" "$@"
}
quoted() { printf "'%s'" "$(printf '%s\n' "$1" | sed "s/'/'\\\\''/g")"; }
if [ -x "$seated_python" ]; then
  look=$(CHAINCOMPILER_PROJECT=$project asks agent look "$here/$name" </dev/null)
  answer=$?
else
  answer=3
fi
# an end without an error is no answer: one that knows the question says so in its last line
[ $answer -ne 0 ] || printf '%s\n' "$look" | grep -qx 'looked 1' || answer=2
again="Seat the agent again as it was, with the ChainCompiler you have now: chaincompiler agent seat $(quoted "$here/$name"){{AGAIN}}"
case $answer in
  0) ;;
  1) echo "run-$name: not started" >&2; exit 1 ;;
  3) echo "run-$name: not started: the ChainCompiler that seated this agent is not there any more, or not whole ($seated_python), so nothing" \
       "can say where your login would go. $again" >&2
     exit 1 ;;
  *) renew="$(quoted "$seated_python") -m pip install --upgrade chainaios"
     [ -z "$seated_code" ] || renew="its code is in $(printf '%s\n' "$seated_code" | head -n 1)"
     echo "run-$name: not started: the ChainCompiler that seated this agent is too old to say where your login would go." \
       "Bring it up to date where it stands: $renew. Or: $again" >&2
     exit 1 ;;
esac
leave=$(printf '%s\n' "$look" | sed -n 's/^leave //p')
settings=$(printf '%s\n' "$look" | sed -n 's/^with //p')      # the seat's, and the project's plugins off
[ -n "$settings" ] || settings=$here/$name.settings.json
for var in $leave; do unset "$var"; done
[ -z "$leave" ] || echo "run-$name: left out of this start, since they do not belong to the address its model is reached at:" $leave >&2
unset CHAINCOMPILER_LOGIN_TO
said=${CHAINCOMPILER_TRANSCRIPT-}              # a call's, whose keys are taken out below: the program that called may end before the agent
unset CHAINCOMPILER_TRANSCRIPT
# Every agent this one makes goes on the user's record of made agents. Its commands may write only in its folder and
# the project, so while it runs the record is a file in its own kb/; when the run ends, this launcher, which is
# outside the agent's sandbox, carries those rows into the user's record.
user_record=${CHAINCOMPILER_AIOS_RECORD-}
made="$here/$name/kb/made-agents.json"
CHAINCOMPILER_AIOS_RECORD=$made
export CHAINCOMPILER_AIOS_RECORD
# a session is given no tool server but its seat's: the options below say so, and this says it once more
ENABLE_CLAUDEAI_MCP_SERVERS=false
export ENABLE_CLAUDEAI_MCP_SERVERS
cd "$here/$name" || exit 1
# This shell outlives the agent so that it can carry the record, whichever way the agent is asked to end.
# of settings files it takes the folder's own `settings.json` and the seat's, and no `settings.local.json`: that one Claude Code
# reads at the root of the repository the folder lies in, however far above it that is
# the caller's arguments come before --add-dir, which takes every value after it as a folder
set -- {{AGENT}}{{SERVERS}}{{TOOLS}}--setting-sources project --settings "$settings" "$@" \
  --add-dir "$project"
if [ -t 0 ]; then
  # at a terminal the agent holds it, and the terminal gives an interrupt or a hang-up to the agent and this shell alike
  trap : INT TERM HUP
  claude "$@"
  code=$?
else
  # with none, the agent runs beside this shell, which passes on what it is asked and waits until the agent has ended.
  # A program run beside a shell starts deaf to an interrupt, so an interrupt is passed on as a request to end.
  agent= asked=
  pass() {
    asked=$1
    [ -z "$agent" ] || kill -s "$1" "$agent" 2>/dev/null
  }
  trap 'pass TERM' INT TERM
  trap 'pass HUP' HUP
  ( exec 3<&0 ) 2>/dev/null || exec </dev/null   # a caller may have closed the input there was
  exec 3<&0                               # and it is given no input but what it is handed: this shell's own
  claude "$@" <&3 3<&- 9<&- &             # 9 is the lock of a call: this shell holds it until all is done, and the agent never has it to let go
  agent=$!
  exec 3<&-
  [ -z "$asked" ] || pass "$asked"        # asked before there was an agent to pass it to
  while :; do
    wait "$agent"
    code=$?
    # a signal ends the wait, not the agent: wait again while it is there
    [ "$code" -gt 128 ] && kill -0 "$agent" 2>/dev/null || break
  done
fi
if [ -n "$user_record" ]; then
  CHAINCOMPILER_AIOS_RECORD=$user_record
else
  unset CHAINCOMPILER_AIOS_RECORD
fi
if [ -f "$made" ] && ! asks agent record "$made" >/dev/null; then
  echo "run-$name: the agents $name made are not on your record of made agents; they are listed in $made, and" \
    "\`chaincompiler agent record $made\` puts them on it" >&2
fi
if [ -f "$said" ]; then asks agent tidy "$here/$name" "$said" </dev/null; fi
exit $code
