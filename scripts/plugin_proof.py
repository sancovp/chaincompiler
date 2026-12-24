#!/usr/bin/env python3
"""plugin_proof.py — the proof of the plugin, on the base skill package's clean seat (DESIGN.md §16).

The seat, the install into it, the session run in it and the transcript reader are the base skill package's
`clean_seat.py`, and the structure check its `plugin_check.py` (`../paia-base-kit/DESIGN.md` §9), each imported from the
installed copy of `paia-base-kit` — the `installPath` `claude plugin list --json` gives — or from the folder `--base-kit`
or `PAIA_BASE_KIT` names. What is this plugin's own stays here: the install checks beyond the seat's general ones (the
release's version, every shipped skill nested ones included, the launcher's files and the pinned server), the check that
the session's `python3` imports none of the fifteen, the seat's own uv cache and usage log, and the grade. Every grade is
read from the transcript and the files, never from the session's account.

    python3 plugin_proof.py new ROOT                       make a seat, print its path
    python3 plugin_proof.py check SEAT [--model M]         the seat's positive control
    python3 plugin_proof.py install SEAT --version V [--marketplace sancovp/chaincompiler]
                                                           the seat's signed-out install of every plugin the marketplace
                                                           lists, then this plugin's own checks; one JSON report, exit 0
                                                           only when every check holds
    python3 plugin_proof.py run SEAT --prompt-file F --out T.jsonl [--allowed-tools …] [--model M]
                                                           the seat's python3 checked to import none of the fifteen, then
                                                           one headless session on the user's own login given the plugin's
                                                           installed copy and its dependency's; transcript to --out
    python3 plugin_proof.py grade T.jsonl --work DIR --version V [--allowed-tools …]
                                                           grade a session from its transcript and the files in DIR
    python3 plugin_proof.py structure PLUGIN --ledger L [--record] [--no-validate]
                                                           the base package's release check of a plugin folder
    python3 plugin_proof.py remove ROOT SEAT               remove a seat
"""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_versions import LOWER  # noqa: E402  (the lower bounds a skill's uv line names)
from uvline import server_launch  # noqa: E402  (the one wording of the plugin's server launch)

REPO = Path(__file__).resolve().parent.parent
PLUGIN, MARKETPLACE = "chaincompiler", "chaincompiler"
DEPENDENCY = "paia-base-kit"   # the base skill package the plugin names as a dependency (DESIGN.md §16)
# the first base package whose seat keeps the tool servers of the plugin a session is given (its §9)
SEAT_KEEPS_PLUGIN_SERVERS = (0, 2, 1)
SERVER = "self-interpreter"
# Claude Code's note, in a tool search's result, that a configured server did not connect — naming this one
FAILED_NOTE = re.compile(rf"configured MCP servers failed to connect.*?plugin:{PLUGIN}:{re.escape(SERVER)} \(", re.S)
# the eight capability skills and the distributions each one's uv line names (DESIGN.md §16)
CAPABILITIES = {"forge-attention-chain": "chaincompiler-accc", "forge-cor": "corcc", "forge-skillchain": "sccc",
                "construct-language": "chainaios", "make-prompt": "agent-prompt-engineering",
                "make-persona": "agent-prompt-engineering", "big-generator": "agent-prompt-engineering",
                "persona-generator": "agent-prompt-engineering"}
MODULES = ("rulecatcher", "honeyc", "dietc", "skillchain", "chaincompiler", "accc", "corcc", "sccc", "chainaios", "si",
           "archetype", "ccmarket", "glyphsteer", "personacc", "personapack", "goldenreq")
SKILL_WRITE = re.compile(r">>?\s*[\"']?[^\s\"'<>|;&]*SKILL\.md|\btee\s+(?:-a\s+)?[\"']?[^\s\"']*SKILL\.md|"
                         r"\b(?:cp|mv|install)\s+.*\S*SKILL\.md[\"']?\s*$")
# a write from Python in a command that names a SKILL.md: open() in a write mode, write_text/write_bytes, a copy or a move
PY_WRITE = re.compile(r"\bopen\s*\([^)]*,\s*(?:mode\s*=\s*)?[\"'][^\"']*[wax+]|\.write_(?:text|bytes)\s*\(|"
                      r"\bshutil\.(?:copy\w*|move)\s*\(|\bos\.(?:rename|replace)\s*\(|\.(?:rename|replace)\s*\(")
# what `scripts/plugin-proof-task.md` asks the session to make: the attention chain `debug`, packaged by accc
TASK = {"name": "debug", "kind": "attention-chain", "chain": "[Symptom] ⇒ [Repro] ⇒ |Localize|"}


# ── the base skill package, found ──────────────────────────────────────────────────────────────────────────────────
class NoBaseKit(SystemExit):
    """The base skill package could not be found, or is older than a step needs: the message says which and what to do."""

    def __init__(self, why: str):
        super().__init__(json.dumps({"ok": False, "why": why}))


_KIT: dict[str, object] = {}
_GIVEN: list[str] = []          # the folder `--base-kit` named, when it named one
_KIT_DIR: list[Path] = []       # the base package's folder, once found this run
KIT_LISTING_SECONDS = 60        # how long `claude plugin list --json` is given before its listing counts as unread


def version_of(folder: Path) -> tuple[int, ...]:
    """A plugin folder's version from its manifest, as numbers; `()` when it states none."""
    try:
        v = json.loads((folder / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("version", "")
        return tuple(int(x) for x in re.findall(r"\d+", str(v))[:3])
    except (OSError, ValueError, json.JSONDecodeError):
        return ()


def kit_dir() -> Path:
    """The base skill package's plugin folder: the one `--base-kit` or `PAIA_BASE_KIT` names, else the newest installed
    copy `claude plugin list --json` names on this login — found once a run and kept, so a lookup that failed is never
    run again from the path that reports it."""
    if _KIT_DIR:
        return _KIT_DIR[0]
    found = _find_kit_dir()
    _KIT_DIR.append(found)
    return found


def _find_kit_dir() -> Path:
    named = _GIVEN[0] if _GIVEN else os.environ.get("PAIA_BASE_KIT")
    if named:
        d = Path(named).resolve()
        if not (d / "tools" / "clean_seat.py").is_file():
            raise NoBaseKit(f"{named} is not the base skill package's plugin folder (no tools/clean_seat.py in it)")
        return d
    # a listing that could not be read says nothing about what is installed, so it is refused as unread, never as absent
    unread = "could not read the plugins installed on this login: `claude plugin list --json` "
    retry = " — run it again, or name the base package's plugin folder with --base-kit or PAIA_BASE_KIT"
    try:
        run = subprocess.run(["claude", "plugin", "list", "--json"], capture_output=True, text=True,
                             stdin=subprocess.DEVNULL, timeout=KIT_LISTING_SECONDS)
    except OSError as e:
        raise NoBaseKit(f"{unread}could not start ({e}){retry}") from e
    except subprocess.TimeoutExpired as e:
        raise NoBaseKit(f"{unread}did not answer in {KIT_LISTING_SECONDS} s{retry}") from e
    if run.returncode != 0:
        said = (run.stderr or run.stdout).strip().splitlines()[-1:] or ["no message"]
        raise NoBaseKit(f"{unread}exited {run.returncode}: {said[0]}{retry}")
    try:
        listed = json.loads(run.stdout)
    except json.JSONDecodeError as e:
        raise NoBaseKit(f"{unread}did not answer JSON{retry}") from e
    if not isinstance(listed, list):
        raise NoBaseKit(f"{unread}did not answer a list{retry}")
    found = [Path(p["installPath"]) for p in listed if isinstance(p, dict)
             and str(p.get("id", "")).startswith(f"{DEPENDENCY}@") and p.get("installPath")
             and (Path(p["installPath"]) / "tools" / "clean_seat.py").is_file()]
    if not found:
        raise NoBaseKit(f"the base skill package is not installed on this login: install {DEPENDENCY}, or name its "
                        "plugin folder with --base-kit or PAIA_BASE_KIT")
    return max(found, key=version_of)


def kit(module: str):
    """A program of the base skill package (`clean_seat` or `plugin_check`), imported from its plugin folder."""
    if module not in _KIT:
        path = kit_dir() / "tools" / f"{module}.py"
        spec = importlib.util.spec_from_file_location(f"paia_{module}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _KIT[module] = mod
    return _KIT[module]


def kit_for_sessions() -> object:
    """The seat a session runs at: the base package at the version whose seat keeps the plugin's own tool servers,
    since a seat that keeps them out would start this plugin's session with no self-interpreter."""
    have = version_of(kit_dir())
    if have < SEAT_KEEPS_PLUGIN_SERVERS:
        need = ".".join(map(str, SEAT_KEEPS_PLUGIN_SERVERS))
        raise NoBaseKit(f"the base skill package at {kit_dir().name or '?'} is version "
                        f"{'.'.join(map(str, have)) or 'unknown'}; a session's seat needs {need} or newer, whose seat "
                        f"keeps the plugin's own tool servers — update {DEPENDENCY}, or name a newer folder with "
                        "--base-kit")
    return kit("clean_seat")


def quietly(fn, *args) -> tuple[int, dict]:
    """Run one of the seat's commands, which prints a JSON report, and return its exit code and that report."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = fn(*args)
    text = buf.getvalue().strip()
    try:
        return code, json.loads(text)
    except json.JSONDecodeError:
        return code, {"printed": text}


# ── the seat ────────────────────────────────────────────────────────────────────────────────────────────────────────
def cmd_new(root: str) -> int:
    return kit("clean_seat").cmd_new(root)


def cmd_remove(root: str, seat: str) -> int:
    return kit("clean_seat").cmd_remove(root, seat)


def cmd_check(seat: str, model: str | None) -> int:
    return kit_for_sessions().cmd_check(seat, ["--model", model] if model else [])


def require_seat(seat: str) -> Path:
    s = kit("clean_seat").seat_of(seat)
    if s is None:
        raise SystemExit(json.dumps({"ok": False, "refused": seat, "why": "not a seat made by `new`"}))
    return s


# ── the install ─────────────────────────────────────────────────────────────────────────────────────────────────────
def shipped_skills(root: Path) -> list[str]:
    """Every skill a plugin folder ships, nested ones included: each `SKILL.md` under its `skills/`."""
    return sorted(p.relative_to(root / "skills").as_posix() for p in (root / "skills").rglob("SKILL.md"))


LAUNCH_FILES = ("run.py", "server/launch.py", "server/initialize.json", "server/tools.json", "server/protocol_versions.json")


def package_version(plugin: Path, folder: str) -> str | None:
    """The version of a package a plugin folder carries, from its build file; None where it is not there."""
    file = plugin / "packages" / folder / "pyproject.toml"
    return tomllib.loads(file.read_text(encoding="utf-8"))["project"]["version"] if file.is_file() else None


def own_install_checks(listed: list[dict], version: str) -> tuple[dict, dict]:
    """This plugin's own checks of its install, beyond the seat's: listed enabled at the release, its dependency
    beside it, every shipped skill in its installed copy, and a `.mcp.json` launching the launcher, with the launcher's
    files, `run.py` and the server's own package at the release there."""
    entry = next((p for p in listed if p.get("id") == f"{PLUGIN}@{MARKETPLACE}"), {})
    base_kit = next((p for p in listed if str(p.get("id", "")).startswith(f"{DEPENDENCY}@")), {})
    cached = Path(entry["installPath"]) if entry.get("installPath") else None
    mcp = json.loads((cached / ".mcp.json").read_text()) if cached and (cached / ".mcp.json").is_file() else {}
    server = mcp.get("mcpServers", {}).get(SERVER, {})
    cached_skills = shipped_skills(cached) if cached and (cached / "skills").is_dir() else []
    checks = {
        "listed_enabled_at_the_release": entry.get("enabled") is True and entry.get("version") == version,
        "its_dependency_installed_and_enabled": base_kit.get("enabled") is True,
        "cached_copy_holds_every_shipped_skill": bool(cached_skills) and cached_skills == shipped_skills(REPO),
        "mcp_starts_the_server_it_carries": {k: server.get(k) for k in server_launch()} == server_launch()
                                            and bool(cached) and all((cached / f).is_file() for f in LAUNCH_FILES)
                                            and package_version(cached, "si") == version,
    }
    return checks, {"cached_skills": cached_skills, "cached_mcp": mcp,
                    "listed": {k: entry.get(k) for k in ("id", "version", "enabled", "scope")},
                    "dependency": {k: base_kit.get(k) for k in ("id", "version", "enabled", "scope")}}


def seat_listing(cs, s: Path) -> tuple[list[dict], str | None]:
    """The seat's plugin listing, and why it could not be read when it could not — the base package's `read_listing`
    (0.2.3 and newer) tells an unread listing from an empty one; an older copy's `listed` cannot, so it names none."""
    env = cs.seat_env(CLAUDE_CONFIG_DIR=str(s / "config"))
    if hasattr(cs, "read_listing"):
        got, _, unread = cs.read_listing(env, s)
        return got, unread
    return cs.listed(env, s), None


def cmd_install(seat: str, version: str, marketplace: str) -> int:
    cs = kit("clean_seat")
    s = require_seat(seat)
    code, seat_report = quietly(cs.cmd_install, str(s), marketplace)
    listed, unread = seat_listing(cs, s)
    own, evidence = own_install_checks(listed, version)
    if hasattr(cs, "read_listing"):
        own = {"plugin_listing_read": unread is None, **own}
    else:      # an older base package cannot tell an unread listing from an empty one, so no check claims a read
        evidence["listing_read"] = ("not told: the installed base package has no read_listing (0.2.3 and newer), "
                                    "so a listing it could not read reads as empty")
    if unread:
        evidence["listing_unread"] = unread
    report = {"pass": code == 0 and all(own.values()), "seat": {"exit": code, **seat_report},
              "checks": own, **evidence}
    print(cs.strip(json.dumps(report, indent=2, ensure_ascii=False), s))
    return 0 if report["pass"] else 1


# ── the run ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def python_imports_none(env: dict, cwd: Path) -> dict:
    """The seat's `python3` imports none of the fifteen — so nothing the session runs can come from this machine."""
    probe = ("import importlib.util, json; "
             f"print(json.dumps({{m: importlib.util.find_spec(m) is not None for m in {list(MODULES)!r}}}))")
    r = subprocess.run(["python3", "-c", probe], env=env, cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    found = json.loads(r.stdout) if r.returncode == 0 else {}
    which = subprocess.run(["sh", "-c", "command -v python3"], env=env, capture_output=True, text=True).stdout.strip()
    return {"python3": which, "importable": sorted(m for m, ok in found.items() if ok), "checked": bool(found)}


def plugin_dirs(listed: list[dict]) -> list[str]:
    """The folders a session is given so that the plugin loads: its own installed copy, then its dependency's. Claude
    Code refuses a plugin given by its folder whose dependency is not loaded beside it, and an install brings both. A
    plugin listed switched off is one no session loads, so it is left out."""
    on = [p for p in listed if p.get("enabled") is True and p.get("installPath")]
    own = [p["installPath"] for p in on if p.get("id") == f"{PLUGIN}@{MARKETPLACE}"]
    deps = [p["installPath"] for p in on if str(p.get("id", "")).startswith(f"{DEPENDENCY}@")]
    return own[:1] + deps[:1]


def lacking(listed: list[dict]) -> str | None:
    """What a session would lack of the plugin and its dependency — not installed, or installed and switched off —
    or None when it is given both."""
    said = []
    for name, matches in ((PLUGIN, lambda i: i == f"{PLUGIN}@{MARKETPLACE}"),
                          (DEPENDENCY, lambda i: i.startswith(f"{DEPENDENCY}@"))):
        held = [p for p in listed if matches(str(p.get("id", ""))) and p.get("installPath")]
        if not any(p.get("enabled") is True for p in held):
            said.append(f"{name} is " + ("switched off" if held else "not installed"))
    return " and ".join(said) or None


def sidecar_of(out: str) -> Path:
    """Where the seat's `run` writes what it started the session with: `T.env.json` beside a `T.jsonl` transcript."""
    p = Path(out)
    return p.with_suffix(".env.json") if p.suffix == ".jsonl" else p.with_suffix(p.suffix + ".env.json")


def cmd_run(seat: str, prompt_file: str, out: str, allowed: list[str], model: str | None) -> int:
    cs = kit_for_sessions()
    s = require_seat(seat)
    listed, unread = seat_listing(cs, s)
    if unread:
        print(json.dumps({"ok": False, "why": f"the seat's plugin listing could not be read: {unread}"}))
        return 1
    lack = lacking(listed)
    if lack:
        print(json.dumps({"ok": False, "why": f"this seat cannot load the plugin: {lack} — run `install` first"}))
        return 1
    uv_cache = s / "uv-cache"
    if uv_cache.exists() and any(uv_cache.iterdir()):
        print(json.dumps({"ok": False, "why": "the seat's uv cache is not empty"}))
        return 1
    uv_cache.mkdir(exist_ok=True)
    work = s / "work"
    work.mkdir(exist_ok=True)
    # the session runs on the user's own login, so its usage hook would log into the user's own configuration
    # folder; the seat names its own log, and the grade reads it
    usage_log = s / "skill-usage.jsonl"
    if usage_log.exists():
        usage_log.unlink()
    named = {"UV_CACHE_DIR": str(uv_cache), "CHAINCOMPILER_SKILL_USAGE": str(usage_log)}
    pre = python_imports_none(cs.seat_env(**named), work)
    ours = {**pre, "uv_cache_empty_before": True, "usage_log": str(usage_log)}
    if not pre["checked"] or pre["importable"]:
        sidecar_of(out).write_text(json.dumps(ours, indent=2))
        print(json.dumps({"ok": False, "why": "the seat's python3 imports some of the fifteen", "pre": pre}))
        return 1
    code, report = quietly(cs.cmd_run, str(s), prompt_file, out, [PLUGIN, DEPENDENCY], [], False,
                           [f"{k}={v}" for k, v in named.items()], str(work), allowed, model, None, None, False, [])
    side = sidecar_of(out)
    started = json.loads(side.read_text()) if side.is_file() else {}
    side.write_text(json.dumps({**started, **ours}, indent=2))
    print(json.dumps({"ok": code == 0, "exit": code, "seat": report, "pre": pre}, ensure_ascii=False))
    return code


# ── the grade ───────────────────────────────────────────────────────────────────────────────────────────────────────
def frontmatter(p: Path) -> dict | None:
    """A `SKILL.md`'s frontmatter as Claude Code's loader reads it, the skill read through SkillTree's skill type
    (the market package's `loader_frontmatter`)."""
    from ccmarket.metadata import loader_frontmatter
    from skilltree import Skill
    return loader_frontmatter(Skill.read(p.parent, errors="replace"))


def frontmatter_ok(p: Path) -> bool:
    fm = frontmatter(p)
    return fm is not None and isinstance(fm.get("name"), str) and isinstance(fm.get("description"), str)


def is_task_output(p: Path) -> bool:
    """The skill the task asks for, as accc packages it: its name, its kind, and the task's chain in a rune block."""
    fm = frontmatter(p) or {}
    blocks = re.findall(r"```rune\n(.*?)\n```", p.read_text(encoding="utf-8"), re.S)
    return fm.get("name") == TASK["name"] and fm.get("kind") == TASK["kind"] and TASK["chain"] in [b.strip() for b in blocks]


def grade(transcript: Path, work: Path, version: str, allowed: list[str]) -> dict:
    cs = kit("clean_seat")      # the transcript reader every grader shares
    evs = cs.events(transcript)
    calls = cs.tool_calls(evs)
    init = next((e for e in evs if e.get("type") == "system" and e.get("subtype") == "init"), {})
    result = next((e for e in reversed(evs) if e.get("type") == "result"), {})
    servers = init.get("mcp_servers", []) or []
    ours = [m for m in servers if str(m.get("name", "")).split(":")[-1] == SERVER]
    others = [m.get("name") for m in servers if m not in ours]
    norm = lambda n: re.sub(r"[^A-Za-z0-9]", "_", n)
    granted_others = [t for t in allowed for o in others if norm(t).startswith(f"mcp__{norm(o)}__")]
    server_calls = [c for c in calls if c["name"].startswith("mcp__") and SERVER.replace("-", "_") in norm(c["name"])]
    skill_seen = [name for name in CAPABILITIES for c in calls
                  if (c["name"] == "Skill" and name in json.dumps(c["input"]))
                  or (c["name"] == "Read" and c["input"].get("file_path", "").endswith(f"{name}/SKILL.md"))]
    uv_runs = [c for c in calls if c["name"] == "Bash" and not c["error"] and c["answered"]
               and any(re.search(rf"{'uv run --no-project' if d in LOWER else 'run[.]py'}\b.*--with\s+\"?{re.escape(d)}"
                                 rf"(\[[^\]]*\])?{'>=' + re.escape(LOWER[d]) if d in LOWER else ''}(?![\w.=<>-])",
                                 c["input"].get("command", ""))
                       for n, d in CAPABILITIES.items() if n in skill_seen)]
    hand_written = sorted({c["input"].get("file_path", "") for c in calls if c["name"] in ("Write", "Edit", "MultiEdit")
                           and c["input"].get("file_path", "").endswith("SKILL.md")}
                          | {c["input"].get("command", "")[:200] for c in calls if c["name"] == "Bash"
                             and (SKILL_WRITE.search(c["input"].get("command", ""))
                                  or ("SKILL.md" in c["input"].get("command", "")
                                      and PY_WRITE.search(c["input"].get("command", ""))))})
    made = sorted(work.rglob("SKILL.md")) if work.is_dir() else []
    parsed = [p for p in made if frontmatter_ok(p)]
    task_output = [p for p in parsed if is_task_output(p)]
    # The session's start lists a server still connecting as `pending`; it connected when the session was then offered
    # or answered one of its tools, and it did not when Claude Code's own note — written into a tool search's result —
    # names it as failed to connect. Text the session read elsewhere (the plugin's README and DESIGN carry the same
    # words) is never that note. Connected proves the plugin's launcher answered; the real server is proven by its tool's
    # answer (`server_tool_answered_without_error`).
    offered = [t for t in cs.tool_references(evs) if SERVER.replace("-", "_") in norm(t)]
    answered = any(c["answered"] and not c["error"] for c in server_calls)
    # the session's start: the time the seat's `run` wrote beside the transcript, else its first timestamped event
    sidecar = sidecar_of(str(transcript))
    side = json.loads(sidecar.read_text()) if sidecar.is_file() else {}
    started = side.get("started_at")
    start_from = "the started_at the seat's run wrote beside the transcript"
    if not started:                                   # a transcript whose run did not record the start
        started = next((e["timestamp"] for e in evs if e.get("timestamp")), None)
        start_from = ("the transcript's first timestamped event, later than the session's start, so the seconds are a "
                      "lower bound")
    first_answer = next((c["answered_at"] for c in server_calls if c["answered"] and not c["error"]), None)
    failed_notes = [c["result"][:300] for c in calls if c["name"] == "ToolSearch" and FAILED_NOTE.search(c["result"])]
    # the plugin's usage hook: every skill the session opened with the Skill tool is a line of the seat's own log.
    # A transcript whose run named no log is not held to it.
    usage_log = side.get("usage_log")
    opened = [str(c["input"].get("skill") or c["input"].get("command") or "") for c in calls
              if c["name"] == "Skill" and not c["error"]]
    logged = []
    if usage_log and Path(usage_log).is_file():
        for line in Path(usage_log).read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                logged.append(str(json.loads(line).get("skill", "")))
            except json.JSONDecodeError:
                continue
    hook_logged = usage_log is None or all(name in logged for name in opened if name)
    checks = {
        "server_connected": bool(ours) and not failed_notes
                            and all(m.get("status") in ("connected", "pending") for m in ours)
                            and (all(m.get("status") == "connected" for m in ours) or bool(offered) or answered),
        "other_servers_granted_no_tool": not granted_others,
        "server_tool_answered_without_error": answered,
        "capability_skill_followed": bool(skill_seen),
        "its_python_ran_through_its_uv_line": bool(uv_runs),
        "a_skill_dir_written_whose_frontmatter_parses": bool(parsed) and not hand_written,
        "the_skill_is_the_capabilitys_output": bool(task_output),
        "session_succeeded": result.get("subtype") == "success" and not result.get("is_error"),
        "the_usage_hook_logged_each_skill_opened": hook_logged,
    }
    return {"checks": checks, "pass": all(checks.values()),
            "evidence": {"mcp_servers": servers, "other_servers": others, "allowed_tools": allowed,
                         "server_tools_offered": offered, "server_failed_to_connect": failed_notes,
                         "server_calls": [{"name": c["name"], "error": c["error"], "result": c["result"][:300],
                                           "seconds_to_answer": cs.seconds(c["asked_at"], c["answered_at"])}
                                          for c in server_calls],
                         "session_started_at": started, "session_start_from": start_from,
                         "seconds_from_session_start_to_server_answer": cs.seconds(started, first_answer),
                         "capability_skills_seen": sorted(set(skill_seen)),
                         "uv_runs": [c["input"].get("command", "")[:400] for c in uv_runs],
                         "skill_dirs_made": [p.relative_to(work).as_posix() for p in made],
                         "frontmatter_parses": [p.relative_to(work).as_posix() for p in parsed],
                         "task_output": [p.relative_to(work).as_posix() for p in task_output],
                         "hand_written_skill_files": hand_written,
                         "usage_log_named": bool(usage_log), "skills_opened": opened, "skills_logged": logged,
                         "tool_calls": len(calls), "result": (result.get("result") or "")[:800],
                         "cost_usd": result.get("total_cost_usd"), "turns": result.get("num_turns")}}


def cmd_grade(transcript: str, work: str, version: str, allowed: list[str]) -> int:
    g = grade(Path(transcript), Path(work), version, allowed)
    print(json.dumps(g, indent=2, ensure_ascii=False))
    return 0 if g["pass"] else 1


# ── the structure check ─────────────────────────────────────────────────────────────────────────────────────────────
def cmd_structure(plugin: str, ledger: str, record: bool, validate: bool) -> int:
    """The base package's release check of a plugin folder — run on the publish dry run's clone, which holds exactly
    the files the public repository receives, its ledger kept where the publisher leaves things out."""
    return kit("plugin_check").main([plugin, "--ledger", ledger, *(["--record"] if record else []),
                                     *([] if validate else ["--no-validate"])])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="the proof of the plugin, on the base skill package's clean seat")
    ap.add_argument("--base-kit", help="the base skill package's plugin folder (default: its installed copy)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new"); n.add_argument("root")
    c = sub.add_parser("check"); c.add_argument("seat"); c.add_argument("--model")
    i = sub.add_parser("install"); i.add_argument("seat"); i.add_argument("--version", required=True)
    i.add_argument("--marketplace", default="sancovp/chaincompiler")
    r = sub.add_parser("run"); r.add_argument("seat"); r.add_argument("--prompt-file", required=True)
    r.add_argument("--out", required=True); r.add_argument("--allowed-tools", nargs="*", default=[])
    r.add_argument("--model")
    g = sub.add_parser("grade"); g.add_argument("transcript"); g.add_argument("--work", required=True)
    g.add_argument("--version", required=True); g.add_argument("--allowed-tools", nargs="*", default=[])
    st = sub.add_parser("structure"); st.add_argument("plugin"); st.add_argument("--ledger", required=True)
    st.add_argument("--record", action="store_true"); st.add_argument("--no-validate", action="store_true")
    rm = sub.add_parser("remove"); rm.add_argument("root"); rm.add_argument("seat")
    a = ap.parse_args(argv)
    if a.base_kit:
        _GIVEN[:] = [a.base_kit]
    if a.cmd == "new":
        return cmd_new(a.root)
    if a.cmd == "check":
        return cmd_check(a.seat, a.model)
    if a.cmd == "install":
        return cmd_install(a.seat, a.version, a.marketplace)
    if a.cmd == "run":
        return cmd_run(a.seat, a.prompt_file, a.out, a.allowed_tools, a.model)
    if a.cmd == "grade":
        return cmd_grade(a.transcript, a.work, a.version, a.allowed_tools)
    if a.cmd == "structure":
        return cmd_structure(a.plugin, a.ledger, a.record, not a.no_validate)
    return cmd_remove(a.root, a.seat)


if __name__ == "__main__":
    sys.exit(main())
