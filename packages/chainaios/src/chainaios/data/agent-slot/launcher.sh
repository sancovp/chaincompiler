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
cd "$here/$name" || exit 1
# This shell outlives the agent so that it can carry the record: an interrupt, a hang-up or a request to end reaches
# the agent itself (it shares this shell's process group and terminal), and this shell waits for it to finish.
trap : INT TERM HUP
# the caller's arguments come before --add-dir, which takes every value after it as a folder
claude {{AGENT}}{{SERVERS}}--setting-sources project,local --settings "$here/$name.settings.json" "$@" \
  --add-dir "$project"
code=$?
if [ -n "$user_record" ]; then
  CHAINCOMPILER_AIOS_RECORD=$user_record
else
  unset CHAINCOMPILER_AIOS_RECORD
fi
if [ -f "$made" ] && command -v chaincompiler >/dev/null 2>&1; then
  chaincompiler agent record "$made" >/dev/null 2>&1
fi
exit $code
