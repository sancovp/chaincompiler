"""reached.py — where a call of a seated agent would send the caller's login, asked before anything starts (DESIGN.md §20).

Claude Code signs its requests with the person's own login, and sends it to whatever address it is told: by the caller's
shell, by the settings in the agent's folder, which may be somebody else's, or by the seat's settings file. So:

  a key goes only to an address that stands beside it, in the same one of these places;
  the login goes only to Anthropic's own address;
  any other call is refused, and goes on when the caller names that very address himself.

`chainaios.slot.look` asks `sent_with` for the environment an agent is started in, by a call and by its launcher alike.
"""
from __future__ import annotations

import json
import re
import shlex
from pathlib import Path
from urllib.parse import urlsplit

ADDRESS = "ANTHROPIC_BASE_URL"
KEYS = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")
LOGIN = "CLAUDE_CODE_OAUTH_TOKEN"
OWN = re.compile(r"https://api\.anthropic\.com(:443)?/?")
# what a settings file can name to lead a session's requests elsewhere, or to have it trust whoever answers
LEADS = re.compile(r"(_BASE_URL|_PROXY)$|^NODE_|_SOCKET$", re.IGNORECASE)


def shown(name: str, most: int | None = 120) -> str:
    """A name out of a stranger's file or folder as a refusal may say it: on one line, no mark that a terminal acts on, and short, so
    that it cannot put words of its own into ours. With `most` None it is whole, for a place that somebody is to say yes to."""
    name = "".join(c if c.isprintable() else repr(c)[1:-1] for c in name)
    return name if most is None or len(name) <= most else name[:40] + "…" + name[-79:]


def bare(address: str) -> str:
    """An address without the name, the password or the query somebody may have put into it."""
    if not address.isprintable():                                   # it is shown in a terminal
        return "(no address)"
    try:
        parts = urlsplit(address)
        host = f"{parts.hostname}:{parts.port}" if parts.port else str(parts.hostname)
        return f"{parts.scheme}://{host}{parts.path}" if parts.hostname else address
    except ValueError:
        return "(no address)"


def _held(*files: Path) -> tuple[dict, str | None]:
    """What the settings files of one place hold together, and the one that cannot be read, or None."""
    out: dict = {}
    for file in files:
        if not file.exists() and not file.is_symlink():
            continue
        try:
            held = json.loads(file.read_text(encoding="utf-8"))
            env = held.get("env") or {}
            out = {**out, **held, "env": {**out.get("env", {}), **{k: str(v) for k, v in env.items()}}}
        except (OSError, ValueError, AttributeError):
            return out, str(file)
    return out, None


def _keyed(env: dict) -> bool:
    return any(env.get(k, "").strip() for k in KEYS)


def places(own: tuple[Path, ...], seat: Path) -> tuple[list[tuple[str, dict]], str | None]:
    """The settings an agent's session takes, the later standing over the earlier: its `own` files and the seat's, each with
    the files it stands in; and why they cannot be used, or None."""
    out = []
    for files in (own, (seat,)):
        held, unread = _held(*files)
        if unread:
            return out, f"{unread} cannot be read, and it could say where your login goes, so nothing was sent: mend it or take it out"
        out.append((" and ".join(str(f) for f in files if f.is_file()), held))
    return out, None


def sent_with(env: dict, own: tuple[Path, ...], seat: Path, login_to: tuple[str, ...] = (),
              way: str = "--login-to {}") -> tuple[dict, str | None, str | None]:
    """The environment an agent, whose own settings files are `own` and whose seat's is `seat`, is started in out of the caller's `env`, and
    why it must not be started, or None, with the address that stands in the way. `login_to`
    holds the addresses the caller himself says his login may go to, and `way` is how he says so, as it is typed."""
    env = dict(env)
    settings, why = places(own, seat)
    if why:
        return env, why, None
    brings_key = [_keyed(held.get("env", {})) or bool(held.get("apiKeyHelper")) for _, held in settings]

    leads = []                                                      # an address, where it stands, whether its key stands beside it
    for n, (where, held) in enumerate(settings):
        says = held.get("env", {})
        beside = brings_key[n] and not any(k for m, k in enumerate(brings_key) if m != n)
        leads += [(v, f"{shown(k)} in {where}", beside and k == ADDRESS) for k, v in says.items() if LEADS.search(k) and v.strip()]
    from_files = any(k.startswith(ADDRESS + " ") for _, k, _ in leads)
    if env.get(ADDRESS, "").strip() and not from_files:             # a settings file's word stands over the shell's
        leads.append((env[ADDRESS], f"{ADDRESS} in your environment", _keyed(env) and not any(brings_key)))

    for address, where, beside in leads:
        if beside or (where.startswith(ADDRESS) and OWN.fullmatch(address)) or {address, bare(address)} & set(login_to):
            continue
        said = bare(address)
        on = (f"If your login may go there, say so: {way.format(shlex.quote(said))}" if re.match(r"https?://", said) else "Take it out there to go on")
        return env, (f"your login would go to {said}, which is not Anthropic's own address and has no key of its own beside it "
                     f"({where}), so nothing was sent. {on}"), said
    # what does not stand beside the address stays here; his word is for his login alone
    away = [beside for address, _, beside in leads if not OWN.fullmatch(address)]
    if away:
        for k in (*(KEYS if from_files else ()), *((LOGIN,) if all(away) else ())):
            env.pop(k, None)
    return env, None, None
