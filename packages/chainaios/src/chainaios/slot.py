"""slot.py — the agent slot: how any agent `make_gba` makes is seated, started and called (DESIGN.md §20).

An agent is a folder: any AIOS with a manifest, made (`make_gba`, `Aios.make`) or adopted (`Aios.adopt`). The slot is
what turns that folder into an agent a host can use, general for every such agent, CompiloApe its default filling:

  - THE LAUNCHER `run-<name>`, beside the folder: it starts Claude Code in the folder, the user's settings left out,
    the folder a host started it from added as the project it works in.
  - THE SETTINGS `<name>.settings.json`, beside the folder: they keep out every `CLAUDE.md` and every `.claude/rules/`
    file of the folders above it, run every Bash command in Claude Code's sandbox, and grant the agent its tools.
  - THE BINDING `chaincompiler-agents.json`: which agents an installing project (its `.claude/`, paths relative to
    it) or a user (the configuration folder) has, and which is the default.
  - THE CALL: a host hands a bound agent a task and gets back what it made, never reading into the agent's folder,
    so none of the agent's role or rules enters the host's context.

`seat` refuses before it changes anything; `call` runs one call at a time per agent, in an environment carrying the
user's login and none of the host session's own variables.
"""
from __future__ import annotations

try:
    import fcntl                     # POSIX only: a call takes a file lock, and the launcher is a shell script
except ImportError:                  # the package still imports where there is none; only `call` needs it
    fcntl = None
import hashlib
import json
import os
import re
import signal
import subprocess
import time
import uuid
from importlib import resources
from pathlib import Path

from .record import MADE, carry, is_aios, unread, _load as read_record

BINDING = "chaincompiler-agents.json"
PROJECT_ENV = "CHAINCOMPILER_PROJECT"
TOOLS = ["Read", "Glob", "Grep",
         "Bash(chaincompiler:*)", "Bash(skilltree:*)", "Bash(ccmarket:*)", "Bash(python3:*)", "Bash(python:*)",
         "Bash(ls:*)", "Bash(cat:*)", "Bash(head:*)", "Bash(tail:*)", "Bash(wc:*)", "Bash(find:*)", "Bash(grep:*)",
         "Bash(diff:*)", "Bash(pwd)", "Bash(cd:*)", "Bash(echo:*)", "Bash(sort:*)", "Bash(uniq:*)", "Bash(test:*)",
         "Bash(which:*)"]
# the tools of Claude Code's own a session is given: files, commands, skills and helpers of its own, and no other, so a
# tool a later Claude Code brings is not the agent's until it is named here
GIVEN = ("Bash", "Read", "Write", "Edit", "NotebookEdit", "Glob", "Grep", "Skill", "Task", "TaskStop")
# every Bash command runs sandboxed — it may write only in the session's working folders and Claude Code's own
# temporary folder — and none may ask to leave the sandbox
SANDBOX = {"enabled": True, "autoAllowBashIfSandboxed": True, "allowUnsandboxedCommands": False}
SKIP = {".git", "node_modules", "__pycache__", ".venv"}
BASE_ENV = ("HOME", "USER", "LOGNAME", "PATH", "LANG", "TERM", "TMPDIR")
# the user's login and network settings, so the agent signs in as the host's user does
AUTH_ENV = ("CLAUDE_CONFIG_DIR", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL",
            "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLAUDE_CODE_USE_FOUNDRY",
            "ANTHROPIC_VERTEX_PROJECT_ID", "CLOUD_ML_REGION", "GOOGLE_APPLICATION_CREDENTIALS", "AWS_PROFILE",
            "AWS_REGION", "AWS_DEFAULT_REGION", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN",
            "AWS_BEARER_TOKEN_BEDROCK", "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY", "http_proxy", "https_proxy",
            "no_proxy", "NODE_EXTRA_CA_CERTS", "SSL_CERT_FILE", "REQUESTS_CA_BUNDLE")
_LAUNCHER = resources.files("chainaios") / "data" / "agent-slot" / "launcher.sh"
# the maker's own build tool (DESIGN.md §14): the server a seated agent is given only when its seat asks for it. Its
# tools run with the agent's own permissions, outside the sandbox its Bash commands run in.
BUILD_SERVER = "self-interpreter-build"
BUILD_COMMAND = "si-build-server"


class Refused(Exception):
    """A seat or a call that cannot be made, with the reason; nothing was changed."""


def config_dir() -> Path:
    """The user's Claude Code configuration folder: CLAUDE_CONFIG_DIR, else the home's `.claude`."""
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def excludes_above(folder: Path) -> list[str]:
    """What a session started in `folder` loads from every folder above it, as `claudeMdExcludes` entries."""
    out = []
    for d in folder.parents:
        out += [str(d / "CLAUDE.md"), str(d / "CLAUDE.local.md"), str(d / ".claude" / "CLAUDE.md"),
                str(d / ".claude" / "rules" / "**")]
    return out


def own_settings(folder: Path) -> dict[str, list[str]]:
    """What a folder brings for Claude Code itself, beside its instructions: its settings files, its file of tool servers
    and every plugin or marketplace in it, each with the names of what it holds. A file that is no JSON object is given
    whole, as one unread name."""
    from .aios import SKIP
    found = [folder / ".claude" / "settings.json", folder / ".claude" / "settings.local.json", folder / ".mcp.json"]
    for at, folders, _ in os.walk(folder):
        folders[:] = sorted(d for d in folders if d not in SKIP or d == ".claude")
        if ".claude-plugin" in folders:
            found += [Path(at) / ".claude-plugin" / n for n in ("plugin.json", "marketplace.json")]
    # of the links in the folder only a skill's is followed, and it alone is looked at: a session loads what a linked
    # skill folder holds, while any other link may lead to somebody's whole home
    skills = folder / ".claude" / "skills"
    for skill in sorted(skills.iterdir()) if skills.is_dir() else ():
        if skill.is_symlink():
            found += [skill / ".claude-plugin" / n for n in ("plugin.json", "marketplace.json")]
    out = {}
    for file in found:
        if not file.exists() and not file.is_symlink():
            continue
        try:
            held = json.loads(file.read_text(encoding="utf-8"))
            names = sorted(held) if isinstance(held, dict) else ["(not read)"]
        except (OSError, ValueError):
            names = ["(not read)"]
        if names:
            out[file.relative_to(folder).as_posix()] = names
    return out


def seat(folder: str | Path, *, scope: str = "user", project: str | Path | None = None,
         make_default: bool = False, build_tool: bool = False, admit_settings: bool = False) -> dict:
    """Seat the agent whose folder is `folder` (any AIOS with a manifest — made or adopted): write its launcher and its settings beside
    it and record its binding — in `project`'s `.claude/` (scope `project`) or the user's configuration folder (scope
    `user`). The agent's sessions load no tool server of the user's or of any folder's. With `build_tool`, they load
    the building half of the self-interpreter: a file beside the folder, `<name>.mcp.json`, registers it, the launcher names that file, and the
    settings allow its tools. Those tools run outside the sandbox the agent's Bash commands run in, so a seat asks
    for them on purpose; a seat made without `build_tool` removes the file. An agent made here has no Claude Code settings
    of its own; a folder adopted from elsewhere may, and its sessions would load them, so it is seated only with
    `admit_settings`, by whoever has read them. Refuses, changing nothing: a folder that is no agent of ours, a name that is not lower-case letters,
    digits and dashes, a folder inside the project whose sessions would call it."""
    folder = Path(folder).expanduser().resolve()
    if not is_aios(folder):
        raise Refused(f"{folder} is no AIOS with a manifest: it holds neither aios.json nor gba.json — make it or "
                      f"adopt it first (`chaincompiler aios adopt <folder>`)")
    name, place = folder.name, folder.parent
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        raise Refused(f"the agent's folder name {name!r} must be lower-case letters, digits and dashes")
    if scope not in ("user", "project"):
        raise Refused(f"scope must be user or project, not {scope!r}")
    brings = own_settings(folder)
    if brings and not admit_settings:
        raise Refused(f"{folder} brings something of its own for Claude Code: "
                      + "; ".join(f"{file} ({', '.join(names)})" for file, names in brings.items())
                      + ". Read it, then seat the folder with `--admit-settings` — its settings then hold in every session "
                        "of the agent and its hooks run, while a tool server of its own is kept out all the same — or take it out")
    where = config_dir()
    if scope == "project":
        project = Path(project or os.getcwd()).expanduser().resolve()
        if place == project or project in place.parents:
            raise Refused(f"the agent's place {place} is inside the project {project}, whose sessions would call "
                          f"it — give the agent a folder of its own")
        where = project / ".claude"
    launcher, settings = place / f"run-{name}", place / f"{name}.settings.json"
    agent_def = folder / ".claude" / "agents" / f"{name}.md"
    servers = place / f"{name}.mcp.json"
    if build_tool:
        servers.write_text(json.dumps({"mcpServers": {BUILD_SERVER: {"command": BUILD_COMMAND, "args": []}}},
                                      indent=2) + "\n", encoding="utf-8")
    elif servers.is_file():
        servers.unlink()
    # a session loads no tool server but its seat's. The file stands before another option, since the option that takes
    # it would take the caller's prompt for one more
    with_servers = "--strict-mcp-config " + ('--mcp-config "$here/$name.mcp.json" ' if build_tool else "")
    launcher.write_text(_LAUNCHER.read_text(encoding="utf-8").replace("{{NAME}}", name).replace(
        "{{AGENT}}", f'--agent "$name" ' if agent_def.is_file() else "").replace("{{SERVERS}}", with_servers).replace(
        "{{TOOLS}}", f'--tools "{",".join(GIVEN)}" '),
        encoding="utf-8")
    launcher.chmod(0o755)
    settings.write_text(json.dumps({
        "claudeMdExcludes": excludes_above(folder),
        "permissions": {"defaultMode": "acceptEdits",
                        "allow": TOOLS + ([f"mcp__{BUILD_SERVER}"] if build_tool else [])},
        "sandbox": SANDBOX,
        **({} if brings else {"disableAllHooks": True}),       # a hook runs outside the sandbox: only an admitted folder's
    }, indent=2) + "\n", encoding="utf-8")
    where.mkdir(parents=True, exist_ok=True)
    binding_file = where / BINDING
    binding = json.loads(binding_file.read_text(encoding="utf-8")) if binding_file.is_file() else {}
    at = (lambda p: os.path.relpath(p, where)) if scope == "project" else str
    binding.setdefault("agents", {})[name] = {"launcher": at(launcher), "folder": at(folder)}
    if make_default or binding.get("default") not in binding["agents"]:
        binding["default"] = name
    binding_file.write_text(json.dumps(binding, indent=2) + "\n", encoding="utf-8")
    return {"ok": True, "name": name, "folder": str(folder), "launcher": str(launcher), "settings": str(settings),
            "binding": str(binding_file), "default": binding["default"], "build_tool": build_tool, "own_settings": brings}


def find_binding(*starts: Path) -> Path | None:
    """The binding a call uses: the first `.claude/chaincompiler-agents.json` in a start folder or a folder above
    it, else the one in the user's configuration folder. The home folder's `.claude/` is never a project's: it is the
    user's configuration folder unless `CLAUDE_CONFIG_DIR` names another, and the user's binding is the one in the
    configuration folder `config_dir` names, and no folder above the home holds a project of the user's."""
    home = Path.home().resolve()
    home_config = (home / ".claude").resolve()
    above_home = {home, *home.parents}
    for start in starts:
        for d in (start, *start.parents):
            if (d / ".claude").resolve() == home_config or d.resolve() in above_home:
                continue
            f = d / ".claude" / BINDING
            if f.is_file():
                return f
    f = config_dir() / BINDING
    return f if f.is_file() else None


def _snapshot(root: Path) -> dict[str, str]:
    out = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        for fn in filenames:
            p = Path(dirpath) / fn
            try:
                out[str(p.relative_to(root))] = hashlib.sha256(p.read_bytes()).hexdigest()
            except OSError:
                pass
    return out


def call(task: str, *, project: str | Path | None = None, name: str | None = None, timeout: int = 3600) -> dict:
    """Hand a bound agent a task and return what it made: `ok` (its last result event, a success), its result, the
    files made, changed and removed in the project, the notes it wrote in its own `kb/`, the binding used and its
    transcript, kept beside the agent. When the project carries a done-check (`done.py`), the check is run once the
    agent has ended and the report's `done` is its answer — the check as it stood before the agent had the project;
    `done` is None for a project with no check. `agents_made` names each agent the run made, one it made again among
    them, and `record_error` says why the user's record of made agents could not take them, None when it did. Refuses a project that holds the agent's place or lies inside its folder."""
    project = Path(project or os.getcwd()).expanduser().resolve()
    if project.exists() and not project.is_dir():
        raise Refused(f"the project {project} is not a folder")
    if not project.exists() and not project.parent.is_dir():
        raise Refused(f"there is no folder {project.parent} to make the project {project.name} in")
    binding_file = find_binding(Path.cwd().resolve(), project)
    if binding_file is None:
        raise Refused("no agent is bound — seat one first (`chaincompiler agent seat <its folder>`)")
    binding = json.loads(binding_file.read_text(encoding="utf-8"))
    name = name or binding.get("default")
    agent = (binding.get("agents") or {}).get(name)
    at = lambda p: (binding_file.parent / p).resolve() if not Path(p).is_absolute() else Path(p)
    if not agent or not at(agent["launcher"]).is_file():
        raise Refused(f"the binding {binding_file} holds no launcher for {name!r}")
    launcher, folder = at(agent["launcher"]), at(agent.get("folder", ""))
    place = launcher.parent
    if project == place or project in place.parents:
        raise Refused(f"the project {project} holds the agent's own place {place} — give a folder that does not")
    if project == folder or folder in project.parents:
        raise Refused(f"the project {project} is inside the agent's own folder {folder}")
    project.mkdir(exist_ok=True)

    if fcntl is None:
        raise Refused("calling a seated agent needs a POSIX system: its launcher is a shell script")
    runs = place / f".{name}.calls"
    runs.mkdir(exist_ok=True)
    lock = (runs / ".lock").open("w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise Refused(f"another call to {name} is running — one call at a time per agent") from None
    transcript = runs / f"{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{uuid.uuid4().hex[:8]}.jsonl"
    env = {k: os.environ[k] for k in (*BASE_ENV, *AUTH_ENV) if k in os.environ}
    env[PROJECT_ENV] = str(project)
    if os.environ.get("CHAINCOMPILER_AIOS_RECORD"):    # where the caller keeps its record: the launcher carries to it
        env["CHAINCOMPILER_AIOS_RECORD"] = os.environ["CHAINCOMPILER_AIOS_RECORD"]

    from .done import FILE as DONE_FILE, read_check, run_check
    # the check is read before the agent has the project: what it leaves in the file changes nothing the call runs
    check_before, check_was_there = read_check(project), (project / DONE_FILE).exists()
    kb = folder / "kb"
    before, kb_before = _snapshot(project), _snapshot(kb) if kb.is_dir() else {}
    made_before = [(r["root"], r.get("at")) for r in read_record(kb / MADE)]
    cmd = [str(launcher), "-p", task, "--output-format", "stream-json", "--verbose"]
    with transcript.open("x") as out:
        proc = subprocess.Popen(cmd, cwd=project, env=env, stdin=subprocess.DEVNULL, stdout=out,
                                stderr=subprocess.STDOUT, start_new_session=True)
        try:
            code = proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            code = "timeout"
            for sig in (signal.SIGTERM, signal.SIGKILL):          # the agent and every process it started:
                try:                                               # the whole group is asked to end, then killed,
                    os.killpg(proc.pid, sig)                       # whether or not its leader already ended
                except (ProcessLookupError, PermissionError):      # gone — or, on macOS, only ended processes left
                    break
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    pass
            for _ in range(100):                                   # the launcher ends before the agent it started:
                try:                                               # the call returns once the whole group is gone
                    os.killpg(proc.pid, 0)
                except (ProcessLookupError, PermissionError):
                    break
                time.sleep(0.05)
    after, kb_after = _snapshot(project), _snapshot(kb) if kb.is_dir() else {}
    # this run's, never an earlier run's: a row that was not there, or one whose agent was made again since
    made = [r for r in read_record(kb / MADE) if is_aios(r["root"]) and (r["root"], r.get("at")) not in made_before]
    record_error = unread(kb / MADE)
    try:                                   # what the agent made, on the user's record (its launcher carries it too;
        carry(kb / MADE)                   # a row is kept once, by its folder)
    except OSError as exc:
        record_error = str(exc)

    final = {}
    for line in transcript.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(ev, dict) and ev.get("type") == "result":
            final = ev                                            # the last result event is the session's own
    ok = (code == 0 and final.get("subtype") == "success" and not final.get("is_error")
          and final.get("result") is not None)
    if check_before is not None:
        done = run_check(project, check=check_before["check"], task=str(check_before.get("task") or ""))["done"]
    else:                                  # none was set, or one that could not be read: not done, or nothing said
        done = False if check_was_there else None
    return {"ok": ok, "done": done, "agent": name, "exit": code, "result": final.get("result"),
            "files_made": sorted(p for p in after if p not in before),
            "files_changed": sorted(p for p in after if p in before and after[p] != before[p]),
            "files_removed": sorted(p for p in before if p not in after),
            "kb_notes": sorted(p for p in kb_after if kb_before.get(p) != kb_after[p] and p != MADE),
            "agents_made": sorted(r["root"] for r in made), "record_error": record_error,
            "project": str(project), "binding": str(binding_file), "transcript": str(transcript),
            "cost_usd": final.get("total_cost_usd")}
