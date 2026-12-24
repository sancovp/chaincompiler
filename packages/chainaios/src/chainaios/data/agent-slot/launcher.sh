#!/bin/sh
# run-{{NAME}} — starts the agent {{NAME}} with its AIOS loaded. Written beside the agent's folder by
# `chaincompiler agent seat`; every path it uses is found from where this file really sits, a link to it followed.
#
#   run-{{NAME}} [claude arguments ...]
#
# The folder you start it from (or CHAINCOMPILER_PROJECT) is added to the session as the project it works in; every
# argument is passed on to `claude` (`-p "<task>"` runs it headless; a bare prompt starts it with that prompt).
self=$0
while [ -L "$self" ]; do
  link=$(readlink -- "$self")
  case $link in /*) self=$link ;; *) self=$(dirname -- "$self")/$link ;; esac
done
here=$(CDPATH= cd -- "$(dirname -- "$self")" && pwd)
name={{NAME}}
project=${CHAINCOMPILER_PROJECT:-$PWD}
if [ -d "$here/.$name.venv/bin" ]; then
  PATH="$here/.$name.venv/bin:$PATH"
  export PATH
fi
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
# the caller's arguments come before --add-dir, which takes every value after it as a folder
set -- {{AGENT}}{{SERVERS}}{{TOOLS}}--setting-sources project,local --settings "$here/$name.settings.json" "$@" \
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
  claude "$@" <&3 3<&- &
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
if [ -f "$made" ] && ! chaincompiler agent record "$made" >/dev/null; then
  echo "run-$name: the agents $name made are not on your record of made agents; they are listed in $made, and" \
    "\`chaincompiler agent record $made\` puts them on it" >&2
fi
exit $code
