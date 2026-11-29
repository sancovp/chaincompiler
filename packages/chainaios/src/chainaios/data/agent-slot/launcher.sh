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
cd "$here/$name" || exit 1
# the caller's arguments come before --add-dir, which takes every value after it as a folder
exec claude {{AGENT}}--setting-sources project,local --settings "$here/$name.settings.json" "$@" \
  --add-dir "$project"
