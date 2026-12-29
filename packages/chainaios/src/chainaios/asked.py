"""asked.py — which model a call of a seated agent asks and where, and how the call stands, in words a program can hold
(DESIGN.md §20). `chainaios.slot.call` uses it, and `chaincompiler agent state` says it while a call is still going.

THE MODEL. Who calls may name it, and the address it is reached at; what he leaves out, the agent's own folder says, else
Claude Code. An address named by the caller is given the key he names for it and no other: neither his login nor a key that
stands in his shell goes there. Any other address is asked about by `chainaios.reached`, and told in the answer.

HOW IT STANDS. `state` is one of
  going      the agent is at work
  answered   it ended with an answer
  failed     it ended without one; `why` says why, and `error` is Claude Code's own word for it, where it has one
  stopped    its time was over
  left       the program that called it ended first, and the agent is still at work with nobody waiting; it takes no other call till it has ended
  unknown    a version before 0.8.11 made the newest call, and kept no word of how it ended
  none       it was never called
`wants` lists what only a person can give: a `login`, a `payment`, or a `permission` for one tool; and of a call that was refused,
`login-to`, his word that his login may go to the address named, or `admit-settings`, that he has read what the agent's folder brings.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from urllib.parse import quote, urlsplit
from urllib.request import proxy_bypass_environment

from .reached import ADDRESS, KEYS, LEADS, LOGIN, OWN, bare, places, sent_with, shown

NOW = "now.json"                                # how the newest call stands, among the agent's calls
PROVIDERS = ("CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY")
# what signs a person in: none of it goes to an address the caller names, but the key he names for it
SIGNS_IN = (*KEYS, LOGIN, "ANTHROPIC_VERTEX_PROJECT_ID", "CLOUD_ML_REGION", "GOOGLE_APPLICATION_CREDENTIALS", "AWS_PROFILE", "AWS_REGION",
            "AWS_DEFAULT_REGION", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN", "AWS_BEARER_TOKEN_BEDROCK")
SECRET = (*KEYS, LOGIN, "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN", "AWS_BEARER_TOKEN_BEDROCK")
# the names Claude Code asks for by itself, for a helper or a small task: at another address they are the named model too
ALIASES = ("ANTHROPIC_DEFAULT_OPUS_MODEL", "ANTHROPIC_DEFAULT_SONNET_MODEL", "ANTHROPIC_DEFAULT_HAIKU_MODEL")
SHORTEST = 8                                     # letters of a key: a shorter one is part of ordinary words, and taking it out would spoil what was said
PROXIES = ("https_proxy", "HTTPS_PROXY", "http_proxy", "HTTP_PROXY")
# Claude Code's own words for what went wrong, where a person can put it right
WANTS = {"authentication_failed": "login", "oauth_org_not_allowed": "login", "billing_error": "payment"}


def told_wrong(model: str | None, at: str | None, key_from: str | None) -> str | None:
    """Why the caller's words about the model cannot be used; None when they can."""
    if model is not None and not re.fullmatch(r"[^\s-]\S*", model):
        return f"{model!r} is no model's name"
    if key_from is not None and at is None:
        return "a key is named and no address it is for: say the address too"
    if at is not None:
        try:
            parts = urlsplit(at)
            good = parts.scheme in ("http", "https") and parts.hostname and "@" not in parts.netloc
        except ValueError:
            good = False
        if not good:
            return "the address must be http:// or https:// and a host, with no name or password in it"
    if key_from is not None and not os.environ.get(key_from):
        return f"the key is to be read from {key_from}, and your environment holds nothing of that name"
    if key_from is not None and len(os.environ[key_from].strip()) < SHORTEST:
        return (f"what {key_from} holds has fewer than {SHORTEST} characters, too few to be taken out again if the server says it back: name the variable that holds the whole key, or, for a "
                "server that asks for none, leave --key-from out")
    return None


def reach(env: dict, own: tuple[Path, ...], seat: Path, model: str | None, at: str | None, key_from: str | None,
          login_to: tuple[str, ...], way: str = "--login-to {}") -> tuple[dict, dict, str | None, tuple]:
    """The environment a call is made in, where that leads (`at`, and `by` whose word), and why it cannot be made, or None,
    with what a person can give so that it can."""
    if at is None:
        env, why, asks = sent_with(env, own, seat, login_to, way)
        if why:
            return env, {}, why, ({"what": "login-to", "at": asks, "say": None},) if asks else ()
    settings, why = places(own, seat)
    if why:
        return env, {}, why, ()
    if at is not None:
        for where, held in settings:
            says = [k for k, v in held.get("env", {}).items() if v.strip() and (LEADS.search(k) or k in (*PROVIDERS, *SIGNS_IN))]
            says += ["apiKeyHelper"] if held.get("apiKeyHelper") else []
            if says:
                return env, {}, (f"{where} says where the agent's model is reached or with which key ({', '.join(map(shown, says))}), and that would "
                                 "stand over the address you name, so nothing was sent: take it out there, or call without an address"), ()
        login = key_from is None and bool(OWN.fullmatch(at) or {at, bare(at)} & set(login_to))     # the login may go there, and no key
        env = {k: v for k, v in env.items() if k not in PROVIDERS and (k not in SIGNS_IN or login and k == LOGIN)} | {ADDRESS: at}
        if key_from and OWN.fullmatch(at):                          # Anthropic itself tells an API key from a login's token
            env[LOGIN if os.environ[key_from].startswith("sk-ant-oat") else KEYS[0]] = os.environ[key_from]
        elif not login:
            # never empty: with no token here Claude Code would send the person's own login to that address
            env["ANTHROPIC_AUTH_TOKEN"] = os.environ[key_from] if key_from else "no-key-was-named"
        if model:
            env.update(dict.fromkeys(ALIASES, model))
        return env, {"at": bare(at), "by": "the caller"}, None, ()
    for held, by in (*((held.get("env", {}), where) for where, held in reversed(settings)), (env, "the caller's environment")):
        for k in PROVIDERS:
            if held.get(k):
                return env, {"at": k.rsplit("_", 1)[1].lower(), "by": f"{by}: {k}"}, None, ()
        if held.get(ADDRESS, "").strip():
            return env, {"at": bare(held[ADDRESS]), "by": f"{by}: {ADDRESS}"}, None, ()
    return env, {"at": "Anthropic", "by": "Claude Code"}, None, ()


def through(env: dict, at: str) -> dict:
    """The proxy of the caller's own that a call to `at` goes through, as `reached` tells it, or nothing. It stays, since a company's network may let nothing out
    without it: it carries what is sent, and of an https address it sees the name alone unless it was set up to open it."""
    host = urlsplit(at).hostname if "://" in at else None
    no = env.get("no_proxy") or env.get("NO_PROXY") or ""
    name = next((k for k in PROXIES if env.get(k, "").strip()), None)
    if name is None or host and proxy_bypass_environment(host, {"no": no}):
        return {}
    return {"through": f"{bare(env[name] if '://' in env[name] else 'http://' + env[name])} ({name} in the caller's environment)"}


def keys_in(env: dict, own: tuple[Path, ...], seat: Path) -> list[str]:
    """Every key a call was started with, as far as they are known here: the environment's and the settings files'."""
    held = [env, *(h.get("env", {}) for _, h in places(own, seat)[0])]
    return [h[k].strip() for h in held for k in SECRET if len(h.get(k, "").strip()) >= SHORTEST]


def _as_written(c: str) -> str:
    """One character of a key, as a pattern: as it is, as JSON writes it however many times over, and as an address does."""
    if c.isalnum() and c.isascii():
        return c
    plain = r"\\+" if c == "\\" else r"\\*" + re.escape(c) if c in '"/' else re.escape(c)
    coded = [r"\\+" + u for u in ("(?i:" + r"\\+".join(json.dumps(c)[2:-1].split("\\")) + ")",) if not c.isascii()]
    return f"(?:{'|'.join([plain, *coded, '(?i:' + quote(c, safe='') + ')'])})"


def hide(transcript: Path, keys: list[str]) -> None:
    """Take every key out of a transcript: some servers say back in an error the key they refused. It is found as it is, as JSON writes it, however many times over, as an
    address does, and where a line breaks in it; one that is said in pieces, or in another code, is not. What stays is a new file in the old one's place, whole, so that whoever reads
    meanwhile reads the one or the other, and a child of the agent's that writes on writes into the old one, which nobody can open any more."""
    text = transcript.read_text(encoding="utf-8", errors="replace")
    clean = re.sub(r"sk-ant-[A-Za-z0-9_-]{8,}", "<a key>", text)
    for key in sorted(set(keys), key=len, reverse=True):
        clean = re.sub(r"(?:\\+[nr]|[\r\n])*".join(map(_as_written, key)), "<a key>", clean)
    part = transcript.with_name(transcript.name + ".part")
    part.write_text(clean, encoding="utf-8")
    os.replace(part, transcript)


def heard(transcript: Path) -> dict:
    """What a call's transcript says so far: the last result event, the model asked for and the one that answered, Claude Code's
    word for an error, what is wanted of a person, and the last line that is no event."""
    final, asked, model, error, wants, words = {}, None, None, None, {}, ""
    try:
        lines = transcript.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        lines = []
    for line in lines:
        try:
            ev = json.loads(line)
        except ValueError:
            if line.strip() and not line.startswith("[claude-code:"):
                words = line.strip()
            continue
        if not isinstance(ev, dict):
            continue
        kind, sub = ev.get("type"), ev.get("subtype")
        if kind == "system" and sub == "init":
            asked = asked or ev.get("model")
        elif kind == "system" and sub == "api_retry":
            error = ev.get("error") or error
        elif kind == "system" and sub == "permission_denied":
            wants[ev.get("tool_use_id")] = {"what": "permission", "tool": ev.get("tool_name"), "say": ev.get("message")}
        elif kind == "assistant" and not ev.get("parent_tool_use_id"):
            said = ev.get("message") if isinstance(ev.get("message"), dict) else {}
            error = ev.get("error")                       # an answer that came takes back an error before it
            if not error and said.get("model"):
                model = said["model"]
        elif kind == "result":
            final = ev                                    # the last result event is the session's own
            for d in ev.get("permission_denials") or []:
                wants.setdefault(d.get("tool_use_id"), {"what": "permission", "tool": d.get("tool_name"), "say": None})
    if error in WANTS:
        wants["model"] = {"what": WANTS[error], "say": final.get("result")}
    return {"final": final, "model_asked": asked, "model": model, "error": error, "wants": list(wants.values()), "words": words}


def ended(code: int | str, said: dict, timeout: int) -> dict:
    """How a call that ended stands, from how its program ended and what was `heard`."""
    final = said["final"]
    if code == "timeout":
        return {"state": "stopped", "why": f"it was stopped after {timeout} seconds"}
    if code == 0 and final.get("subtype") == "success" and not final.get("is_error") and final.get("result") is not None:
        return {"state": "answered", "why": None}
    return {"state": "failed", "why": str(final.get("result") or said["words"] or final.get("subtype") or "it ended and said nothing")[:600]}
