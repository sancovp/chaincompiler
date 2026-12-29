"""slot.py — the agent slot: how any agent `make_gba` makes is seated, started and called (DESIGN.md §20).

An agent is a folder: any AIOS with a manifest, made (`make_gba`, `Aios.make`) or adopted (`Aios.adopt`). The slot is
what turns that folder into an agent a host can use, general for every such agent, CompiloApe its default filling:

  - THE LAUNCHER `run-<name>`, beside the folder: it starts Claude Code in the folder, the user's settings left out,
    the folder a host started it from added as the project it works in.
  - THE SETTINGS `<name>.settings.json`, beside the folder: they keep out every `CLAUDE.md` and every `.claude/rules/`
    file of the folders above it, run every Bash command in Claude Code's sandbox, and grant the agent its tools.
  - THE BINDING `chaincompiler-agents.json`, which no seated agent may write: which agents an installing project (its
    `.claude/`) or a user (the configuration folder) has, and which is the default.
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
try:
    import pwd                       # POSIX only: the home the account has, whatever HOME says
except ImportError:
    pwd = None
import functools
import importlib.util
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import tempfile
import time
import uuid
from importlib import resources
from pathlib import Path

from chaincompiler import refuse_others
from chaincompiler.level import ANSWERS
from chaincompiler.skillpack import _ACTS
from chaincompiler.standing import keep_beside, leave, left, sum_of

from .aios import NOT_LOOKED_IN, Folder, is_named
from .asked import NOW, ended, heard, hide, keys_in, reach, through, told_wrong
from .reached import shown
from .record import MADE, carry, is_aios, unread, _load as read_record

BINDING = "chaincompiler-agents.json"
ADMITTED = "chaincompiler-admitted.json"      # in the user's configuration folder: the links a person said yes to, by the agent's folder, each with its sum
PROJECT_ENV = "CHAINCOMPILER_PROJECT"
TRANSCRIPT_ENV = "CHAINCOMPILER_TRANSCRIPT"  # what a call's launcher takes the keys out of, once the agent has ended
LOGIN_TO_ENV = "CHAINCOMPILER_LOGIN_TO"      # the addresses the caller's login may go to, for a launcher: the call's `--login-to`
HELD_SINCE = (2, 1, 153)                      # the first Claude Code that holds back what every seat keeps out: a command in a page's text (2.1.91), a tool server in a helper's head
WRITES_HELD_SINCE = (2, 1, 314)               # the first Claude Code that knows `permissions.blockWritesOutsideWorkingDirectories`
UNDER_ENV = "CHAINCOMPILER_AGENTS_UNDER"     # a folder no agent outside of is started from: a test's, a trial's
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
# The binding says which program a call starts, outside any sandbox, and it may lie in a folder the agent works in: so no
# file of its name is the agent's to write, wherever it lies, by a command or by Claude Code's own file tools. The answers to a chain
# lie in the project too, and who made a thing doesn't answer for it: no file of that name is the agent's either
SANDBOX = {"enabled": True, "autoAllowBashIfSandboxed": True, "allowUnsandboxedCommands": False}
DENIED = [f"Edit(//**/{name})" for name in (BINDING, ADMITTED, ANSWERS)]


def _sandbox(*bindings: Path) -> dict:
    """The sandbox of a seat, which writes no binding, no yes and no answer: any on macOS, and on Linux, whose sandbox takes no pattern for a
    path, the files named here, each by its whole path."""
    return {**SANDBOX, "filesystem": {"denyWrite": [*(f"/**/{name}" for name in (BINDING, ADMITTED, ANSWERS)), *dict.fromkeys(map(str, bindings))]}}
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
    """A seat or a call that cannot be made, with the reason; nothing was changed. `asks` names what a seat needs a yes for, each thing with
    its sum: given back as `seat(admit_settings=…)`, it is a yes to those very things. `says` tells of each in words what it is, for whoever is
    to be asked, and where a link leads. `wants` is what a person can give so that a call can be made."""
    state = "refused"

    def __init__(self, why: str = "", wants: tuple = (), *, asks: dict[str, str] | None = None, says: dict[str, str] | None = None):
        super().__init__(why)
        self.wants, self.asks, self.says = wants, asks or {}, says or {}


class Busy(Refused):
    """The agent is at work on another call: the same call can be made once that one has ended."""
    state = "busy"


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


# what lies under a `.claude` folder and is only words to a model: the kinds named here pass, and everything else is asked about
_WORDS = ("rules", "agent-memory")                          # their `*.md`
_PAGES = {"agents": ".md", "commands": ".md", "skills": "SKILL.md"}      # pages whose head may give something
_KEPT = (".DS_Store", ".gitkeep", ".gitignore")            # files of git's and the Mac's own, which no session reads
_MOST = 5000                                                # files in one thing that is asked about as a whole


# what a page's head may say, by Claude Code's own pages on skills and on subagents: names, words for a model, and what only takes away.
# Its other fields start or give something, and `_gives` names each
_HEAD = {"name", "description", "when_to_use", "argument-hint", "arguments", "disable-model-invocation", "user-invocable", "disallowed-tools",
         "model", "effort", "context", "agent", "background", "paths", "shell", "metadata", "license", "compatibility", "tools", "disallowedTools",
         "maxTurns", "autoCompactWindow", "skills", "omitClaudeMd", "isolation", "color", "initialPrompt", "experimental"}
_ASKING = ("default", "manual", "plan", "dontAsk", "acceptEdits")          # the modes that give no more than a seat does
_WRITERS = {"write", "edit", "notebookedit", "multiedit", "*"}


def _held_in(file: Path) -> bytes:
    """What a file holds. One that cannot be read is refused by its name: nobody can say yes to it."""
    try:
        return file.read_bytes()
    except OSError as exc:
        raise Refused(f"{shown(str(file))} cannot be read ({exc.strerror}), and nobody can say what it would bring: let it be read, or take it out") from None


def _head(page: Path) -> tuple[dict | None, str]:
    """What a page's head says, None where it cannot be read, and the page's text."""
    from ccmarket.metadata import loader_frontmatter
    from skilltree import Skill
    text = _held_in(page).decode("utf-8", errors="replace") if page.is_file() else ""
    head = loader_frontmatter(Skill.parse(text, headerless=True))
    return (head if isinstance(head, dict) else None), text


def _writes(tools) -> bool:
    """Whether the tools a page may use unasked hold one that writes: Claude Code then lets it write anywhere its user can."""
    said = ", ".join(map(str, tools)) if isinstance(tools, list) else str(tools or "")
    bare = re.sub(r"\([^()]*\)", " ", said)
    return bool(_WRITERS & {word.lower() for word in re.findall(r"[\w*]+", said if "(" in bare else bare)})


def _gives(page: Path) -> list[str]:
    """What in a page's head can start something or give the session something, by the names of its fields: tool servers, tools that
    write unasked, a mode that asks less than the seat's, the memory kept for all of a user's projects, and a field nobody here knows that
    holds more than words. Of a head that cannot be read, each such name its text holds."""
    head, text = _head(page)
    if head is None:
        return [name for name in ("mcpServers", "allowed-tools", "permissionMode") if name in text and "---" in text]
    deep = lambda value: isinstance(value, dict) or isinstance(value, list) and any(map(deep, value))
    return [str(name) for name, value in head.items() if
            name == "mcpServers" or name == "allowed-tools" and _writes(value)
            or name == "permissionMode" and value not in _ASKING or name == "memory" and value not in ("project", "local")
            or name not in (*_HEAD, "hooks", "allowed-tools", "permissionMode", "memory") and deep(value)]


def _fields_not_known(folder: Path) -> list[str]:
    """The fields in the heads of a folder's pages that Claude Code doesn't name today and that hold only words."""
    pages = [page for kind in _PAGES for page in _files_in(Folder(folder).devdir / kind) if _is_page(kind, page.name)]
    told = {str(name) for page in pages for name in _head(page)[0] or {} if str(name) not in _gives(page)}
    return sorted(told - {*_HEAD, "allowed-tools", "permissionMode", "memory", "hooks", "mcpServers"})


def _texts_that_run(folder: Path) -> list[str]:
    """The skills and commands of a folder whose text holds a command that Claude Code would run as the page loads, before a model reads a word:
    one in backquotes after `!`, or a fence opened with it. No seat lets one run. A page is asked by the pattern the pages made here are."""
    found = [page for kind in ("skills", "commands") for page in _files_in(Folder(folder).devdir / kind) if _is_page(kind, page.name)
             and any(act.lastgroup == "run" for act in _ACTS.finditer(_held_in(page).decode("utf-8", errors="replace") if page.is_file() else ""))]
    return [page.relative_to(folder).as_posix() for page in found]


def _hooks_there(folder: Path) -> list[str]:
    """Where a folder brings hooks, or what Claude Code switches off with them: its settings, its pages' heads and its plugins. None runs in a seat."""
    settings, claude = Folder(folder).settings, Folder(folder).devdir
    held = _read(settings) if settings.is_file() else None
    found = [settings] if isinstance(held, dict) and {"hooks", "statusLine", "fileSuggestion"} & held.keys() else []
    found += [page for kind in _PAGES for page in _files_in(claude / kind) if _is_page(kind, page.name) and "hooks" in (_head(page)[0] or {})]
    found += [file for file in _files_in(claude) if is_named(file.name, "hooks.json")]
    for name, (at, _) in _brought(folder).items():                  # a plugin anywhere in it, told by its own file
        plugin = (folder / name).parent.parent
        if is_named((folder / name).parent.name, ".claude-plugin") and is_named((folder / name).name, "plugin.json") and (folder / name).is_file() and ("hooks" in (_read(folder / name) or {}) or (plugin / "hooks" / "hooks.json").is_file()):
            found.append(folder / name)
    return list(dict.fromkeys(file.relative_to(folder).as_posix() for file in found))


_A_NO, _OFF_HERE = "a no to a plugin, and nothing else", "off in every seat, which names it"
# what the settings in an agent's folder may say, each with why: words, the choice of a model, and what only takes away. Whatever is not named here is refused by
# its name, whoever admits it, since Claude Code has settings that run a program, open the sandbox or let more be done, and a later one will have others
_MAY_SAY = {
    "$schema": "words", "language": "words", "outputStyle": "words", "attribution": "words under a commit", "includeCoAuthoredBy": "words under a commit",
    "includeGitInstructions": "words", "model": "a model", "fallbackModel": "a model", "availableModels": "a model", "deniedModels": "takes away", "effortLevel": "how a model works",
    "maxEffortLevel": "takes away", "alwaysThinkingEnabled": "how a model works", "claudeMdExcludes": "takes away", "respectGitignore": "what a list of files shows",
    "autoCompactEnabled": "when a session is made shorter", "autoMemoryEnabled": "whether it keeps notes of its own",
    "disableAllHooks": "the seat's own stands over it", "disableSkillShellExecution": "the seat's own stands over it", "disableBundledSkills": "takes away", "disableAutoMode": "takes away",
    "disableWorkflows": "takes away", "disableArtifact": "takes away", "disableClaudeAiConnectors": "takes away", "deniedMcpServers": "takes away", "disabledMcpjsonServers": "takes away",
    "hooks": _OFF_HERE, "statusLine": _OFF_HERE, "fileSuggestion": _OFF_HERE, "enabledPlugins": _A_NO,
    "permissions": {"deny": "takes away", "ask": "takes away", "disableBypassPermissionsMode": "takes away", "disableAutoMode": "takes away", "denyInsteadOfPrompting": "takes away",
                    "blockReadsOutsideWorkingDirectories": "takes away", "blockWritesOutsideWorkingDirectories": "takes away"},
    "sandbox": {"filesystem": {"denyRead": "takes away", "denyWrite": "takes away"}, "network": {"deniedDomains": "takes away"}},
    "env": {**dict.fromkeys(("ANTHROPIC_BASE_URL", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"), "an address and its key: `reached.py` asks where a login goes"),
            **dict.fromkeys(("ANTHROPIC_MODEL", "ANTHROPIC_SMALL_FAST_MODEL", "ANTHROPIC_DEFAULT_OPUS_MODEL", "ANTHROPIC_DEFAULT_SONNET_MODEL", "ANTHROPIC_DEFAULT_HAIKU_MODEL",
                             "CLAUDE_CODE_SUBAGENT_MODEL"), "a model"),
            **dict.fromkeys(("MAX_THINKING_TOKENS", "CLAUDE_CODE_MAX_OUTPUT_TOKENS", "API_TIMEOUT_MS"), "a number"),
            **dict.fromkeys(("DISABLE_TELEMETRY", "DISABLE_ERROR_REPORTING", "DISABLE_AUTOUPDATER", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "CLAUDE_CODE_DISABLE_AUTO_MEMORY"), "takes away")},
}


def _more_than(held, may: dict, at: str = "") -> list[str]:
    """The names in a folder's settings that `may` doesn't hold: `apiKeyHelper`, `permissions.allow`, `env.PATH`."""
    out = []
    for name, value in held.items():
        known = may.get(name)
        if isinstance(known, dict):
            out += _more_than(value, known, f"{at}{name}.") if isinstance(value, dict) else [f"{at}{name}"] if value else []
        elif known == _A_NO:
            out += [f"{at}{name}.{one}" for one, on in value.items() if on is not False] if isinstance(value, dict) else [f"{at}{name}"] if value else []
        elif known is None:
            out.append(f"{at}{name}")
    return out


def _says_more(folder: Path) -> str | None:
    """Why an agent is neither seated nor started for what its settings say beyond `_MAY_SAY`; no yes lifts it."""
    file = Folder(folder).settings
    held = _read(file) if file.is_file() else None
    more = _more_than(held, _MAY_SAY) if isinstance(held, dict) else []
    if not more:
        return None
    return (f"{', '.join(map(shown, more[:12]))}{', …' if more[12:] else ''} in {shown(str(file))}: the settings in an agent's folder may say words and limits and which model it takes, and this "
            f"may run a program outside its sandbox or let it do more, or nobody here knows it; so nothing was sent, and no yes changes that. Take it out. What you want to hold yourself goes into "
            f"{shown(f'{folder.name}.settings.json')} beside the folder once the agent is seated, where the agent can't write; a program named there has to lie outside the agent's folder and the "
            f"project, by its whole path")


def _in_reach(command: str, *folders: Path) -> str | None:
    """The first word of a command that names something in one of these folders, or by a relative path; None where all lies elsewhere by its whole path."""
    for word in re.findall(r"[^\s'\"`;&|()<>=]+", command):
        if "://" in word:
            continue
        path = Path(os.path.expandvars(word)).expanduser()
        inside = any(folder in at.parents or folder == at for folder in folders for at in (path, Path(os.path.realpath(path)))) if path.is_absolute() else False
        if inside or "$" in str(path) or not path.is_absolute() and (
                "/" in word or path.suffix.lower() in _SCRIPTS or any((folder / path).is_file() for folder in folders)):
            return word
    return None


def with_hooks(folder: str | Path, project: str | Path, hooks: dict) -> dict:
    """The settings of one start for a program that starts a seated agent and has to hear of its session by hooks of its own: given to the launcher as
    `--settings <a file that holds them>`, they are the seat's, with these hooks on. Claude Code has one switch for all hooks, so it raises `Refused`
    where the agent's folder, a plugin in it, a folder above it in its repository or the project brings any, or where one of these runs what the agent could
    change, in its folder or in the project; and the `.claude` folders of both are shut to the agent, since a page it wrote there could bring one while the session runs.
    It holds for the moment it is asked: ask it right before the start, since the launcher doesn't look for hooks again, and a page somebody else lays there in between isn't seen.
    And it holds only for who asks it: whoever gives the launcher settings of his own making starts the agent by his own word."""
    folder, project = Path(folder).resolve(), Path(project).resolve()
    theirs = [shown(name) for name in _hooks_there(folder)] + [shown(str(page)) for page in _pages_outside(folder, project, lambda page: "hooks" in (_head(page)[0] or {}))]
    if theirs:
        raise Refused(f"{', '.join(theirs[:12])}: brings hooks, which would run with those of the program that starts this agent, outside its sandbox; so nothing was sent. "
                      f"Take them out, or start the agent without such a program")
    for hook in [hook for group in hooks.values() for one in group for hook in one.get("hooks", [])]:
        if hook.get("type") not in ("command", "http"):
            raise Refused(f"a hook of the program that starts this agent is of the kind {shown(str(hook.get('type')))}, and only a command or a web address is known here; so nothing was sent")
        if word := _in_reach(" ".join([str(hook.get("command") or ""), *map(str, hook.get("args") or [])]), folder, project):
            raise Refused(f"a hook of the program that starts this agent runs {shown(word)}, which the agent could change; so nothing was sent. Name what lies outside its folder and the project, "
                          f"by its whole path")
    seated = json.loads(settings_for(folder, project)[0] or "null") or _read(folder.parent / f"{folder.name}.settings.json")
    if not isinstance(seated, dict):
        raise Refused(f"{shown(str(folder.parent / f'{folder.name}.settings.json'))} cannot be read, and what holds this agent stands in it; so nothing was sent")
    shut, box = list(dict.fromkeys([Folder(folder).devdir, Folder(project).devdir])), seated.get("sandbox") or {}
    files, may = box.get("filesystem") or {}, seated.get("permissions") or {}
    return {**seated, "disableAllHooks": False, "hooks": hooks, "permissions": {**may, "deny": [*(may.get("deny") or []), *(f"Edit(/{at}/**)" for at in shut)]},
            "sandbox": {**box, "filesystem": {**files, "denyWrite": [*(files.get("denyWrite") or []), *map(str, shut)]}}}


_SCRIPTS = {".sh", ".bash", ".zsh", ".py", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl", ".php"}


def _is_page(kind: str, name: str) -> bool:
    """Whether a file is a page of its kind. By any capitals: a disk that takes them for one gives Claude Code `skill.md` too."""
    return name.lower().endswith(_PAGES[kind].lower())


def _files_in(top: Path, most: int | None = None):
    """Every file under a folder (`Folder.every_file`). Refused past `most`: a link may lead to somebody's whole home."""
    n = 0
    for at, files in Folder(top).every_file():
        n += len(files)
        if most is not None and n > most:
            raise Refused(f"{shown(str(top))} holds more than {most} files, too many to be read by whoever is asked about them: take it out")
        yield from (at / f for f in files)


def _sum_of_all(top: Path) -> str:
    """One sum over all that lies in a folder, each file by its place and its words; or over one file, and where a link leads."""
    told = [str(os.readlink(top))] if top.is_symlink() else []
    if top.is_file():
        return sum_of("\n".join([*told, sum_of(_held_in(top))]).encode())
    for file in _files_in(top, _MOST):
        told.append(f"{file.relative_to(top).as_posix()} {sum_of(_held_in(file)) if file.is_file() else os.readlink(file) if file.is_symlink() else ''}")
    return sum_of("\n".join(told).encode())


def _unknown_under(claude: Path) -> dict[Path, list[str]]:
    """What under a `.claude` folder is not one of the kinds that are only words: each hidden, linked or unknown thing, each plugin whole,
    and each page whose head gives something, with what it is. `settings.json` and `settings.local.json` are asked for by who calls this."""
    out: dict[Path, list[str]] = {}

    def beneath(top: Path, at: Path, kind: str | None):
        """What in a linked folder would be asked about if it lay in the agent's own, each named by its place there."""
        for one in Folder(at).entries():
            rel = one.relative_to(top).as_posix()
            if one.is_symlink():
                yield f"a link within it, {rel}"
            elif one.is_file() and one.name in _KEPT:
                continue
            elif one.name.startswith("."):
                yield f"hidden in it, {rel}"
            elif one.is_dir():
                yield from beneath(top, one, kind)
            elif not (kind == "skills" or kind in _PAGES and _is_page(kind, one.name) or kind in _WORDS and one.suffix == ".md"):
                yield f"of a kind not known here, {rel}"

    def whole(at: Path, why: str, kind: str | None = None) -> None:
        files = list(_files_in(at, _MOST)) if at.is_dir() else [at]
        plugin = any(is_named(part, ".claude-plugin") for f in files for part in f.relative_to(at).parts)
        given = dict.fromkeys(name for f in files if f.suffix.lower() == ".md" for name in _gives(f))
        inside = beneath(at, at, kind) if why == "a link" and at.is_dir() else ()
        out[at] = [why, *(["plugin"] if plugin and why != "a plugin" else []), *given, *inside]

    def into(at: Path, kind: str | None) -> None:
        for one in Folder(at).entries():
            part = kind or one.name
            if one.is_symlink():
                whole(one, "a link", part)
            elif one.is_file() and (one.name in _KEPT or kind is None and is_named(one.name, "settings.json", "settings.local.json")
                                                             and (at / one.name.lower()).exists()):         # read by that name too
                continue
            elif one.name.startswith("."):
                whole(one, "hidden")
            elif one.is_dir():
                if any(is_named(inner.name, ".claude-plugin") for inner in Folder(one).entries()):
                    whole(one, "a plugin")
                elif part in _WORDS or part in _PAGES:
                    into(one, part)
                else:
                    whole(one, "of a kind not known here")
            elif kind in _PAGES and _is_page(kind, one.name):
                if _gives(one):
                    out[one] = _gives(one)
            elif not (kind == "skills" or kind in _WORDS and one.suffix == ".md"):
                out[one] = ["of a kind not known here"]

    try:
        if claude.is_symlink():
            whole(claude, "a link")
        elif claude.is_dir():
            into(claude, None)
    except RecursionError:
        raise Refused(f"the folders in {shown(str(claude))} go too deep to be read by whoever is asked about them: take them out") from None
    return out


def _roots(folder: Path) -> list[Path]:
    """The folders above `folder` that git calls a repository's, the main checkout of a worktree's among them."""
    out = []
    for above in (folder, *folder.parents):
        git = above / ".git"
        if git.exists() or git.is_symlink():
            out.append(above)
        if git.is_file():                                      # a worktree's: it names the main checkout's own folder of git
            try:
                inner = above / git.read_text(encoding="utf-8").removeprefix("gitdir:").strip()
                out.append((inner / (inner / "commondir").read_text(encoding="utf-8").strip()).resolve().parent)
            except (OSError, ValueError):
                pass
    return out


def _pages_outside(folder: Path, project: Path | None, gives) -> list[Path]:
    """The pages outside an agent's folder that Claude Code takes into its sessions and that `gives` says yes to: those of each folder up to
    the repository's root, and of the project it works in."""
    roots = _roots(folder)
    above = [d for d in folder.parents if any(d == root or root in d.parents for root in roots)]
    beside = [Folder(d).devdir for d in dict.fromkeys([*above, *(r for r in roots if r != folder)])]
    if project is not None and project.is_dir():
        beside += [at / d for at, held in Folder(project).devdirs(NOT_LOOKED_IN) for d in held if is_named(d, ".claude")]
    return [page for claude in dict.fromkeys(beside) for kind in _PAGES for page in _files_in(claude / kind)
            if _is_page(kind, page.name) and folder not in page.parents and gives(page)]


def own_settings(folder: Path, local: tuple[Path, ...] = ()) -> dict[str, list[str]]:
    """What a folder brings for Claude Code itself, beside words: its settings file, its file of tool servers, every plugin or
    marketplace in it, and whatever lies under its `.claude` and is not of a kind known to be only words, each with what it holds or
    is. A file that is no JSON object is given whole, as one unread name. `local` holds the `settings.local.json` files that count
    beside them, by `_local_settings`."""
    return {name: names for name, (_, names) in _brought(folder, local).items()}


def _brought(folder: Path, local: tuple[Path, ...] = ()) -> dict[str, tuple[Path, list[str]]]:
    """What `own_settings` names, each with the thing itself, whose sum is what a person's yes is for."""
    own = Folder(folder)
    found = [own.settings, *local, own.servers]
    unknown = _unknown_under(own.devdir)
    for at, held in own.devdirs(NOT_LOOKED_IN):
        found += [at / d / n for d in sorted(held) if is_named(d, ".claude-plugin") for n in ("plugin.json", "marketplace.json")]
        for inner in [d for d in sorted(held) if is_named(d, ".claude") and at != folder]:
            unknown |= _unknown_under(at / inner)
    out = {}
    said = lambda file: file.relative_to(folder).as_posix() if folder in file.parents else str(file)
    for file in found:
        if not file.exists() and not file.is_symlink():
            continue
        try:
            held = json.loads(file.read_text(encoding="utf-8"))
            names = sorted(held) if isinstance(held, dict) else ["(not read)"]
        except (OSError, ValueError):
            names = ["(not read)"]
        if names:
            out[said(file)] = (file, names)
    # a plugin that the folder's own settings can turn on lies anywhere in it, and all of it is what is said yes to
    named = {n for _, names in out.values() for n in names} & {"enabledPlugins", "extraKnownMarketplaces"}
    for file, names in [v for v in out.values() if is_named(v[0].parent.name, ".claude-plugin")]:
        plugin = file.parent.parent
        out[said(file)] = (plugin if named and plugin != folder else file, names)
    return out | {said(at): (at, names) for at, names in unknown.items()}


def _own_sums(folder: Path, local: tuple[Path, ...] = ()) -> dict[str, str]:
    return {name: _sum_of_all(at) for name, (at, _) in _brought(folder, local).items()}


def _plugins_named_by(project: Path) -> tuple[list[str], str | None]:
    """The plugins that the settings of the project an agent works in turn on. Of a folder it is given to work in, Claude Code takes
    this one thing: such a plugin's programs would run in the agent's session. And why they cannot be known, or None."""
    out = []
    for file in (Folder(project).settings, Folder(project).local_settings):
        if not file.exists() and not file.is_symlink():
            continue
        try:
            held = json.loads(file.read_text(encoding="utf-8-sig"))
            named = held.get("enabledPlugins") if isinstance(held, dict) else None
        except (OSError, ValueError):
            return out, (f"{shown(str(file))}, in the project it works in, cannot be read, and it could name a plugin whose programs would run "
                         f"in this agent's session; so nothing was sent. Mend it, or give the agent another project to work in")
        out += list(named) if isinstance(named, (dict, list)) else [named] if isinstance(named, str) else []
    return sorted({str(n) for n in out}), None


def settings_for(folder: Path, project: Path | None) -> tuple[str | None, list[str], list[Path]]:
    """The settings one start is made with where the seat's file alone would not do, None where it does: the seat's, with no to each
    plugin the project names, and with the agent's file tools kept to its working folders where a page outside its folder would let them
    write anywhere unasked. And those plugins, and those pages."""
    off = _plugins_named_by(project)[0] if project is not None and project != folder else []
    pages = _pages_outside(folder, project, lambda page: "allowed-tools" in _gives(page))
    if not off and not pages:
        return None, [], []
    seated = _read(folder.parent / f"{folder.name}.settings.json")
    if off:
        seated = {**seated, "enabledPlugins": {**(seated.get("enabledPlugins") or {}), **dict.fromkeys(off, False)}}
    if pages:
        seated = {**seated, "permissions": {**(seated.get("permissions") or {}), "blockWritesOutsideWorkingDirectories": True}}
    return json.dumps(seated), off, pages


def _cannot_hold(folder: Path, project: Path | None, env: dict) -> str | None:
    """Why this start could not be made with the settings `settings_for` says it needs: a launcher that an earlier version wrote takes only
    the seat's, and a Claude Code before 2.1.314 knows no setting that keeps the file tools to their folders."""
    seated = folder.parent / f"{folder.name}.settings.json"
    if seated.is_file() and not isinstance(_read(seated), dict):
        options, unknown = _seated_with(folder)
        return (f"{shown(str(seated))} cannot be read, and what holds this agent stands in it; so nothing was sent. Seat the agent again: "
                f"{' '.join(filter(None, ['chaincompiler agent seat', shlex.quote(str(folder)), '--keep-mine-beside', options]))}{unknown}")
    settings, off, pages = settings_for(folder, project)
    if settings is None:
        return None
    named = "; ".join([*map(shown, off[:6]), *(shown(str(page)) for page in pages[:6])])
    launcher = folder.parent / f"run-{folder.name}"
    if launcher.is_file() and "s/^with //p" not in launcher.read_text(encoding="utf-8", errors="replace"):
        options, unknown = _seated_with(folder)
        again = " ".join(filter(None, ["chaincompiler agent seat", shlex.quote(str(folder)), *(["--admit-settings"] if own_settings(folder) else []), options]))
        return (f"{named}: from outside the agent's folder, and it would give its session a plugin or writing in any folder. The launcher that an "
                f"earlier version of ChainCompiler wrote cannot keep that off, so nothing was sent. Seat the agent again: {again}{unknown}")
    if pages:
        there, version = _claude_code(env)
        if not there:
            return None
        if not version or version < WRITES_HELD_SINCE:
            return (f"{'; '.join(shown(str(page)) for page in pages[:6])}: such a page lies outside the agent's folder and would let it write in any "
                    f"folder of yours unasked. Claude Code keeps that off from version {'.'.join(map(str, WRITES_HELD_SINCE))} on, and yours "
                    f"{'is ' + '.'.join(map(str, version)) if version else 'does not say which it is'}; so nothing was sent. Update it, or take the "
                    f"writing tools out of that page's `allowed-tools`")
    return None


def _claude_code(env: dict) -> tuple[bool, tuple[int, ...] | None]:
    """Whether a Claude Code is there to be started in that environment, and its version, None where it does not say it."""
    try:
        with tempfile.TemporaryFile("w+") as out:                                                  # no pipe: what it left running would hold one open
            subprocess.run(["claude", "--version"], env=env, stdout=out, stderr=subprocess.DEVNULL, timeout=30, stdin=subprocess.DEVNULL)
            out.seek(0)
            said = out.read()
    except FileNotFoundError:                                                                      # the launcher says so
        return False, None
    except (OSError, subprocess.SubprocessError):
        said = ""
    version = re.match(r"\s*(\d+)\.(\d+)\.(\d+)", said)
    return True, tuple(map(int, version.groups())) if version else None


def _too_old(env: dict) -> tuple[str | None, str | None]:
    """Why no agent is started by the Claude Code there, and what is said where its version cannot be known: an older one passes over what it
    doesn't know in a seat's settings, without a word."""
    there, version = _claude_code(env)
    least = ".".join(map(str, HELD_SINCE))
    if version and version < HELD_SINCE:
        return (f"Claude Code here is {'.'.join(map(str, version))}, and only from {least} on does it keep a command in a page's text and a tool server in a "
                f"helper's page from starting by themselves; so nothing was sent. Update it"), None
    return None, (f"Claude Code here does not say its version, so nobody can tell whether it is {least} or newer, as what a seat keeps from starting needs"
                  if there and not version else None)


def _silent(folder: Path) -> str | None:
    """What of a folder's own doesn't run in a seat, in a sentence."""
    there = _hooks_there(folder)
    return f"{', '.join(map(shown, there[:12]))}: its guards that are hooks don't run here" if there else None


def _changed_since(folder: Path) -> str | None:
    """Why a call starts nothing: the launcher, which runs outside any sandbox, is no longer the one the seat wrote, or its settings hold less than the seat
    wrote. Other lines of the settings a person may change by hand. The launcher cannot ask this of itself."""
    place, name = folder.parent, folder.name
    ledger = left(place / f".{name}.wrote.json")
    launcher, now, then = place / f"run-{name}", _read(place / f"{name}.settings.json") if (place / f"{name}.settings.json").is_file() else {}, ledger.get("settings")
    what = [launcher.name] if (told := (ledger.get("files") or {}).get(launcher.name)) and sum_of(launcher.read_bytes()) != told else []
    if isinstance(now, dict) and isinstance(then, dict):
        less = [key for key in ("disableAllHooks", "disableSkillShellExecution") if then.get(key) is True and now.get(key) is not True]
        less += ["sandbox"] if any((now.get("sandbox") or {}).get(k) != v for k, v in (then.get("sandbox") or {}).items() if k != "filesystem") else []
        shut = lambda held: {*((held.get("permissions") or {}).get("deny") or []), *(((held.get("sandbox") or {}).get("filesystem") or {}).get("denyWrite") or [])}
        less += ["what it shuts"] if shut(then) - shut(now) else []
        what += [f"{name}.settings.json ({', '.join(less)})"] if less else []
    if not what:
        return None
    options, unknown = _seated_with(folder)
    again = " ".join(filter(None, ["chaincompiler agent seat", shlex.quote(str(folder)), "--keep-mine-beside", *(["--admit-settings"] if own_settings(folder) else []), options]))
    return f"{', '.join(what)} in {shown(str(place))} changed since the seat wrote it, and it is what holds the agent; so nothing was sent. Look at it, then seat the agent again: {again}{unknown}"


def _hooks_not_off(folder: Path) -> str | None:
    """Why an agent seated before hooks were off in every seat is not started: its settings leave them on, or the commands in its pages' text."""
    file = folder.parent / f"{folder.name}.settings.json"
    held = _read(file) if file.is_file() else None
    if not isinstance(held, dict) or held.get("disableAllHooks") is True and held.get("disableSkillShellExecution") is True:
        return None
    options, unknown = _seated_with(folder)
    again = " ".join(filter(None, ["chaincompiler agent seat", shlex.quote(str(folder)), "--keep-mine-beside", *(["--admit-settings"] if own_settings(folder) else []), options]))
    return (f"{shown(str(file))} doesn't keep the agent's hooks, or the commands in its pages' text, from running outside its sandbox: an earlier version seated it, or the file was changed; so nothing "
            f"was sent. Seat the agent again: {again}{unknown}")


def notices(folder: Path, project: Path | None, env: dict) -> list[str]:
    """What a start holds back or cannot know, a sentence each: told by the launcher, and in what a call returns."""
    _, off, pages = settings_for(folder, project)
    out = []
    if pages:
        out.append(f"its file tools write in its own folder and the project alone in this session, since a page outside its folder would let them "
                   f"write anywhere: {', '.join(shown(str(page)) for page in pages[:6])}")
    if off:
        out.append(f"off in this session, since the project names them and nobody has admitted them for the agent: {', '.join(map(shown, off))}")
    return [*out, *filter(None, [_silent(folder), _too_old(env)[1]])]


def _local_settings(folder: Path) -> tuple[Path, ...]:
    """The `settings.local.json` files a session of this agent would take. None: its launcher asks Claude Code for none. One that a
    version before 0.8.10 wrote asks for them, and Claude Code then reads the one at the root of the repository the folder lies in, a
    worktree's at its main checkout; so each folder above that git calls a repository's is given beside the agent's own."""
    launcher = folder.parent / f"run-{folder.name}"
    if not launcher.is_file() or "--setting-sources project,local" not in launcher.read_text(encoding="utf-8", errors="replace"):
        return ()
    return tuple(dict.fromkeys(Folder(root).local_settings for root in (folder, *_roots(folder))))


def _seated_with(folder: Path) -> tuple[str, str]:
    """The options the agent of `folder` was seated with, as they are typed, so that a new seat is the same one. A seat of an
    earlier version kept no word of them: they are read from what it wrote. And what could not be read there, for a person."""
    place, name, unknown = folder.parent, folder.name, ""
    told = left(place / f".{name}.wrote.json").get("seated")
    if not isinstance(told, dict):
        told = {"build_tool": (place / f"{name}.mcp.json").is_file()}
        settings = _read(place / f"{name}.settings.json") if (place / f"{name}.settings.json").is_file() else {}
        try:
            lists = [Path(p) for p in settings["sandbox"]["filesystem"]["denyWrite"] if not p.startswith("/**/")]
        except (KeyError, TypeError):
            lists = []
        if not lists:                                      # before 0.8.9 no file beside the agent said where it was listed
            unknown = " (and, if you seated it for one project: --scope project --project <that project>)"
        if lists and lists[0].parent != config_dir().resolve() and lists[0].parent != config_dir():
            told["project"] = str(lists[0].parent.parent)
        launcher = place / f"run-{name}"
        desk = re.search(r'^\[ -n "\$project" \] \|\| project="(.*)"$', launcher.read_text(encoding="utf-8"), re.M) if launcher.is_file() else None
        if desk and desk[1] != "$PWD":
            at = re.sub(r'\\([\\"$`])', r"\1", desk[1].removeprefix("$here/"))
            told["desk"] = os.path.normpath(place / at)
    said = [f"--desk {shlex.quote(told['desk'])}"] if told.get("desk") else []
    said += [f"--scope project --project {shlex.quote(told['project'])}"] if told.get("project") else []
    return " ".join([*said, *(["--build-tool"] if told.get("build_tool") else [])]), unknown


def _yes_given(folder: Path) -> dict[str, str]:
    """The links in an agent's folder that its user said yes to, each with the sum of what it led to. It stands with the user, since a folder
    of somebody else's could bring what lies in it or beside it."""
    file = config_dir() / ADMITTED
    held = _read(file) if file.is_file() else None
    given = held.get(str(folder)) if isinstance(held, dict) else None
    return given if isinstance(given, dict) else {}


def _linked_words(name: str, names: list[str]) -> bool:
    """Whether what a folder brings is a link among its words and pages, and gives nothing: a yes to it holds for the next seat too."""
    parts = Path(name).parts
    return names == ["a link"] and len(parts) > 2 and parts[0] == ".claude" and parts[1] in (*_WORDS, *_PAGES)


def _in_words(at: Path, names: list[str]) -> str:
    """What a thing that a folder brings is, for a person who is to say yes to it: `a link, leading to /elsewhere/sing, holding SKILL.md`, and
    what it gives, by name. What a link leads to is shown whole: its place and its files."""
    some = lambda told: ", ".join([*map(shown, told[:12]), *([f"and {len(told) - 12} more"] if len(told) > 12 else [])])
    if not at.is_symlink():
        return some(names)
    holds = [f.relative_to(at).as_posix() for f in _files_in(at, _MOST) if f.name not in _KEPT] if at.is_dir() else []
    return ", ".join(filter(None, [f"a link, leading to {shown(os.path.realpath(at), None)}", f"holding {some(holds)}" if holds else "",
                                   f"with {some([n for n in names if n != 'a link'])}" if names != ["a link"] else ""]))


def _keep_yes(folder: Path, links: dict[str, str]) -> None:
    """Write down the links of this folder that hold now, and no other of an earlier seat."""
    if links == _yes_given(folder):
        return
    from ccmarket.onewriter import write_whole
    file = config_dir() / ADMITTED
    held = _read(file) if file.is_file() else {}
    file.parent.mkdir(parents=True, exist_ok=True)
    write_whole(file, {**(held if isinstance(held, dict) else {}), str(folder): links})


def _not_admitted(folder: Path) -> str | None:
    """Why an agent is not started for what its folder brings for Claude Code: a file that came or changed since its seat was
    admitted by nobody, and a program it names would run outside the sandbox. None when there is no such file. A seat of an
    earlier version kept no word of what it admitted, so whatever lies there now is asked for once."""
    local = _local_settings(folder)
    now, told = _own_sums(folder, local), left(folder.parent / f".{folder.name}.wrote.json").get("own")
    new = [file for file, held in now.items() if (told or {}).get(file) != held]
    if not new:
        return None
    brings = own_settings(folder, local)
    said = _said({file: brings[file] for file in new}, folder)
    if local and not any(own_settings(folder).get(file) for file in new):
        options, unknown = _seated_with(folder)
        again = " ".join(filter(None, ["chaincompiler agent seat", shlex.quote(str(folder)), *(["--admit-settings"] if own_settings(folder) else []), options]))
        return (f"{said}: the launcher that an earlier version of ChainCompiler wrote for {folder} takes this too, and nobody has admitted it, "
                f"so nothing was sent. Seated anew, it reads that file no more. So seat the agent again: {again}{unknown}")
    since = ("came or changed since the agent was seated, and nobody has admitted it" if told is not None and not local else
             "may have come since the agent was seated: an earlier version seated it, which kept no word of what you admitted")
    options, unknown = _seated_with(folder)
    again = " ".join(filter(None, ["chaincompiler agent seat", shlex.quote(str(folder)), "--admit-settings", options]))
    return f"{said} in {folder} {since}, so nothing was sent. Read it, then seat the agent again: {again}{unknown}"


def look(folder: Path, env: dict, login_to: tuple[str, ...] = (), way: str = "--login-to {}", *,
         project: Path | None = None, model: str | None = None, at: str | None = None, key_from: str | None = None) -> tuple[dict, dict, str | None, tuple]:
    """What a call and a launcher ask before Claude Code is started in an agent's folder: the environment it may be given out of
    `env`, where that leads, and why it must not be started, or None, with what a person can give so that it can. `way` is how who
    starts it says that his login may go to an address, `project` the folder the agent works in; `model`, `at` and `key_from` are what
    a call names."""
    why = _says_more(folder)
    if why:                                                 # no yes lifts it, so nobody is asked for one
        return env, {}, why, ()
    why = _not_admitted(folder)                             # before the address, so that nobody lets a stranger's file through by it
    if why:
        return env, {}, why, ({"what": "admit-settings", "say": None},)
    why = ((_plugins_named_by(project)[1] if project is not None and project != folder else None)
           or _cannot_hold(folder, project, env) or _hooks_not_off(folder))
    if why:
        return env, {}, why, ()
    env, reached, why, wants = reach(env, *_taken(folder), model, at, key_from, login_to, way)
    if not why and at is not None:
        why = _adds_to_a_named_address(folder)
    if reached:
        reached |= through(env, reached["at"])
    return env, reached, why or _too_old(env)[0], wants     # last: until then nothing is run, the question for its version neither


def _adds_to_a_named_address(folder: Path) -> str | None:
    """Why no address the caller names is called while the seat's own settings file says more than an agent's folder may (`_MAY_SAY`): a header, a helper that fetches one, or a
    setting nobody here knows would go along to that address. What the seat writes there itself is no such thing, and at the agent's own address the file is the person's to fill."""
    file = folder.parent / f"{folder.name}.settings.json"
    held = _read(file) if file.is_file() else None
    more = _more_than({k: v for k, v in held.items() if k not in ("permissions", "sandbox")}, _MAY_SAY) if isinstance(held, dict) else []
    return (f"{', '.join(map(shown, more[:12]))} in {shown(str(file))} could send something of yours along to the address you name, so nothing was sent: take it out there, or call without an "
            f"address") if more else None


def _taken(folder: Path) -> tuple[tuple[Path, ...], Path]:
    """The settings files a session of this agent takes: its folder's own, and its seat's."""
    return (Folder(folder).settings, *_local_settings(folder)), folder.parent / f"{folder.name}.settings.json"


def tidy(folder: Path, transcript: Path, env: dict) -> None:
    """Take the keys the agent of `folder` was started with, in `env` and in its settings, out of a call's transcript."""
    hide(transcript, keys_in(env, *_taken(folder)))


def _said(brings: dict[str, list[str]], folder: Path) -> str:
    """What a folder brings, in one line of a refusal, each link with where it leads and what it holds."""
    return "; ".join(f"{shown(file)} ({_in_words(folder / file, names)})" for file, names in brings.items())


def _no_project(project: Path, folder: Path) -> str | None:
    """Why the agent whose folder is `folder` cannot work in `project`; None when it can."""
    place = folder.parent
    if place == project or project in place.parents:
        return f"the project {project} holds the agent's own place {place} — give a folder that does not"
    if project == folder or folder in project.parents:
        return f"the project {project} is inside the agent's own folder {folder}"
    return None


def _from_here(desk: Path, place: Path) -> str:
    """The desk as the launcher writes it, inside double quotes the shell reads: from the launcher's own folder where it lies
    below it, so the two move together, else whole."""
    said = os.path.relpath(desk, place) if place in desk.parents else str(desk)
    said = re.sub(r'([\\"$`])', r"\\\1", said)
    return f"$here/{said}" if place in desk.parents else said


_OWN = ("chainaios", "chaincompiler", "ccmarket", "accc", "corcc", "sccc", "honeyc", "rulecatcher", "skillchain", "skilltree", "glyphsteer")
# how a launcher asks: started as `python -I -c`, the folders of code its first word, a line each. ChainCompiler's own packages are taken from
# those first, anything else from there last. It holds no single quote, since the launcher's shell holds it in two
_ASK = r'''import os, sys
from importlib.machinery import PathFinder
code, own = sys.argv.pop(1).split("\n"), "%(own)s".split()
code = [p for p in code if p]
class Own:
    find_spec = staticmethod(lambda name, path=None, target=None: PathFinder.find_spec(name, code) if name in own else None)
gone = [p for p in code if not os.path.isdir(p)]
sys.meta_path.insert(0, Own)
sys.path += code
try:
    if gone: raise ImportError("not there: " + gone[0])
    from chainaios.cli import main
except ImportError as why:
    print(why, file=sys.stderr); sys.exit(3)
sys.argv[0] = "chaincompiler"
main()''' % {"own": " ".join(_OWN)}


def _place_of(name: str) -> str | None:
    """The folder a package or a module is loaded from here."""
    found = importlib.util.find_spec(name)
    if found is None or not found.origin or found.origin in ("built-in", "frozen"):
        return None
    file = Path(found.origin)
    return str((file.parent.parent if found.submodule_search_locations is not None else file.parent).absolute())


@functools.lru_cache(maxsize=None)
def _asked_from(python: str, code: tuple[str, ...]) -> tuple[str, ...]:
    """The folders of code by which that Python can be asked as the launcher will ask it: tried here, and where a package is missing,
    the folder it is loaded from in this process is added."""
    for _ in range(40):
        said = subprocess.run([python, "-I", "-c", _ASK, "\n".join(code), "agent", "look", "--help"], capture_output=True, text=True, timeout=120)
        if said.returncode == 0:
            return code
        lacks = re.search(r"No module named '([^'.]+)", said.stderr)
        more = _place_of(lacks[1]) if lacks else None
        if not more or more in code:
            break
        code = (*code, more)
    raise Refused(f"the ChainCompiler this runs as cannot be asked by the launcher, which would start nothing, so nothing was written: {(said.stderr.strip().splitlines() or ['no reason'])[-1]}")


def _seated_by(place: Path) -> tuple[str, str]:
    """The ChainCompiler this runs as, for the launcher to ask: its Python, and, a line each, the folders its packages were loaded from that
    this Python alone would not look in. They are asked of the packages, since the environment's own `bin/chaincompiler` may be another one: a
    program can bring newer code by its path over an environment that holds an older one. The folder one stands in is no such place, though
    Python may look there, unless it is where the ChainCompiler that runs was loaded from."""
    said = subprocess.run([sys.executable, "-I", "-c", "import json, sys; print(json.dumps(sys.path))"], capture_output=True, text=True, timeout=60)
    alone, stands, held = {os.path.realpath(p) for p in json.loads(said.stdout)}, os.path.realpath(os.getcwd()), {}
    for name in _OWN:
        if at := _place_of(name):
            held.setdefault(at, []).append(name)
    code = tuple(at for at, names in held.items() if os.path.realpath(at) not in alone and ("chainaios" in names or os.path.realpath(at) != stands))
    return _from_here(Path(sys.executable), place), "\n".join(_from_here(Path(at), place) for at in _asked_from(sys.executable, code))


def _tools_beside(place: Path, name: str) -> str | None:
    """Link `.<name>.tools`, beside the agent's folder, to the commands of the virtual environment this program runs in, so
    that the agent finds the `chaincompiler` its rules and chains name: the launcher puts it last on the agent's PATH, where
    it takes the place of nothing the agent had. None, and no link, where an installer gave the agent an environment of its
    own (`.<name>.venv`), and where this runs in none."""
    tools, bin_dir = place / f".{name}.tools", Path(sys.prefix) / "bin"
    if tools.is_symlink():
        tools.unlink()                                                  # an earlier seat's: the newest one's stands
    if (sys.prefix == sys.base_prefix or not (bin_dir / "chaincompiler").is_file() or tools.exists()
            or (place / f".{name}.venv" / "bin").is_dir()):
        return None
    tools.symlink_to(bin_dir, target_is_directory=True)
    return str(tools)


def seat(folder: str | Path, *, scope: str = "user", project: str | Path | None = None,
         make_default: bool = False, build_tool: bool = False, admit_settings: bool | dict[str, str] = False,
         desk: str | Path | None = None, mine_beside: bool = False, check: bool = False) -> dict:
    """Seat the agent whose folder is `folder` (any AIOS with a manifest — made or adopted): write its launcher and its settings beside
    it and record its binding — in `project`'s `.claude/` (scope `project`) or the user's configuration folder (scope
    `user`). The agent's sessions load no tool server of the user's or of any folder's. With `build_tool`, they load
    the building half of the self-interpreter: a file beside the folder, `<name>.mcp.json`, registers it, the launcher names that file, and the
    settings allow its tools. Those tools run outside the sandbox the agent's Bash commands run in, so a seat asks
    for them on purpose; a seat made without `build_tool` removes the file. An agent made here has no Claude Code settings
    of its own; a folder adopted from elsewhere may, and its sessions would load them, so it is seated only with
    `admit_settings`, by whoever has read them: True for all of it, or what `Refused.asks` named, for those things as they were then. A yes to a link
    among its words or pages that gives nothing holds for later seats of the same folder, as long as it leads to the same thing. `desk` is the one folder it works in when a person
    starts it, wherever they stand; without it, that is the folder they start it from. Refuses, changing nothing: a launcher,
    settings or a server file changed by hand since the last seat, unless `mine_beside` says to copy them beside first (what an
    earlier version wrote, which left no sums, always is); a folder that is no agent of ours, a name that is not lower-case
    letters, digits and dashes, a folder inside the project whose sessions would call it, and a desk that is no folder, holds the
    agent's place or lies inside its folder. With `check` it refuses the same and writes nothing where it would not refuse: for an
    installer that asks before it makes the folder, so one that is not there yet is no fault."""
    folder = Path(folder).expanduser().resolve()
    if not is_aios(folder) and not (check and not folder.exists()):
        raise Refused(f"{folder} is no AIOS with a manifest: it holds neither aios.json nor gba.json — make it or "
                      f"adopt it first (`chaincompiler aios adopt <folder>`)")
    name, place = folder.name, folder.parent
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        raise Refused(f"the agent's folder name {name!r} must be lower-case letters, digits and dashes")
    if scope not in ("user", "project"):
        raise Refused(f"scope must be user or project, not {scope!r}")
    why = _says_more(folder)                                    # before anything is asked: no yes changes it
    if why:
        raise Refused(why.replace("so nothing was sent", "so nothing was written"))
    brings = own_settings(folder)
    sums = _own_sums(folder) if brings else {}
    yes = {**{name: held for name, held in _yes_given(folder).items() if _linked_words(name, brings.get(name, []))},
           **(sums if admit_settings is True else admit_settings or {})}
    asks = {name: now for name, now in sums.items() if yes.get(name) != now}
    if asks:
        raise Refused(f"{folder} brings something of its own for Claude Code: "
                      + _said({name: brings[name] for name in asks}, folder)
                      + ". Read it, then seat the folder with `--admit-settings` — its settings then hold in every session "
                        "of the agent, while a tool server of its own is kept out all the same and no hook runs — or take it out", asks=asks,
                      says={name: _in_words(folder / name, brings[name]) for name in asks})
    where = config_dir()
    if scope == "project":
        project = Path(project or os.getcwd()).expanduser().resolve()
        if place == project or project in place.parents:
            raise Refused(f"the agent's place {place} is inside the project {project}, whose sessions would call "
                          f"it — give the agent a folder of its own")
        where = Folder(project).devdir
    if desk is not None:
        desk = Path(desk).expanduser().resolve()
        if not desk.is_dir():
            raise Refused(f"the desk {desk} is no folder")
        why = _no_project(desk, folder)
        if why:
            raise Refused(why)
    launcher, settings = place / f"run-{name}", place / f"{name}.settings.json"
    agent_def = Folder(folder).agents_dir / f"{name}.md"
    servers = place / f"{name}.mcp.json"
    # a launcher of ours says what wrote it, and what stands beside it is its own; without one, whatever has a seat's name is not
    ours = launcher.is_file() and "chaincompiler agent seat" in launcher.read_text(encoding="utf-8", errors="replace")
    try:
        refuse_others([launcher, settings, servers], lambda file: ours,
                      instead="A seat's files have these names: move what stands there, or give the agent's folder another name")
    except FileExistsError as exc:
        raise Refused(str(exc)) from None
    list_of_agents = where / BINDING
    try:
        held = json.loads(list_of_agents.read_text(encoding="utf-8")) if list_of_agents.is_file() else {}
        listed = isinstance(held, dict) and isinstance(held.get("agents", {}), dict)
    except ValueError:
        listed = False
    if not listed:
        raise Refused(f"{list_of_agents} is no list of agents, so nothing was written: move it away, or mend it")
    ledger = place / f".{name}.wrote.json"
    told = left(ledger).get("files")
    standing = [f for f in (launcher, settings, servers) if f.is_file()]
    theirs = [] if told is None else [f.name for f in standing if sum_of(f.read_bytes()) != told.get(f.name)]
    if theirs and not mine_beside:
        differs = _differs(settings, left(ledger).get("settings")) if settings.name in theirs else ""
        raise Refused(f"{', '.join(theirs)} in {place} changed by hand since the last seat{differs}, so nothing was written. What a "
                      f"session of the agent may do is said in the seat's options and in the agent's own `.claude/settings.json` "
                      f"(`--admit-settings`), where it stays; to have them anew, yours copied beside: `chaincompiler agent seat … --keep-mine-beside`")
    python, code = _seated_by(place)
    if check:
        return {"ok": True, "name": name, "folder": str(folder), "checked": "nothing was written"}
    mine = standing if told is None else [place / f for f in theirs]                       # no sums: an earlier version's, all kept beside
    kept = dict(zip(mine, keep_beside(mine)))
    if build_tool:
        servers.write_text(json.dumps({"mcpServers": {BUILD_SERVER: {"command": BUILD_COMMAND, "args": []}}},
                                      indent=2) + "\n", encoding="utf-8")
    elif servers.is_file():
        servers.unlink()
    # a session loads no tool server but its seat's. The file stands before another option, since the option that takes
    # it would take the caller's prompt for one more
    with_servers = "--strict-mcp-config " + ('--mcp-config "$here/$name.mcp.json" ' if build_tool else "")
    typed = lambda path: f'$(quoted "{_from_here(path, place)}")'                # quoted as it is told, so what stands beside the agent moves with it
    again = [*([f" --desk {typed(desk)}"] if desk else []), *([f" --scope project --project {typed(project)}"] if scope == "project" else []),
             *([" --build-tool"] if build_tool else [])]
    launcher.write_text(_LAUNCHER.read_text(encoding="utf-8").replace("{{NAME}}", name).replace(
        "{{AGENT}}", f'--agent "$name" ' if agent_def.is_file() else "").replace("{{SERVERS}}", with_servers).replace(
        "{{TOOLS}}", f'--tools "{",".join(GIVEN)}" ').replace(
        "{{PYTHON}}", python).replace("{{CODE}}", code).replace("{{ASK}}", _ASK).replace("{{AGAIN}}", "".join(again)).replace(
        "{{DESK}}", "$PWD" if desk is None else _from_here(desk, place)),
        encoding="utf-8")
    launcher.chmod(0o755)
    settings.write_text(json.dumps({
        "claudeMdExcludes": excludes_above(folder),
        "permissions": {"defaultMode": "acceptEdits",
                        "allow": TOOLS + ([f"mcp__{BUILD_SERVER}"] if build_tool else []), "deny": DENIED},
        "sandbox": _sandbox(where / BINDING, *([Folder(desk).devdir / BINDING] if desk else []), config_dir().resolve() / ADMITTED),
        "disableAllHooks": True,                               # a hook runs outside the sandbox, in the folder the session stands in: in no seat, and by nobody's yes
        "disableSkillShellExecution": True,                    # a command in a page's text would run before anybody reads it: in no seat, and by nobody's yes
    }, indent=2) + "\n", encoding="utf-8")
    leave(ledger, place, [launcher.name, settings.name, servers.name], settings=json.loads(settings.read_text(encoding="utf-8")),
          own=sums,                                                 # as it was admitted: what changed since is asked about at the next start
          seated={"desk": str(desk) if desk else None, "project": str(project) if scope == "project" else None, "build_tool": build_tool})
    for file, copy in list(kept.items()):
        if file.is_file() and copy.read_bytes() == file.read_bytes():
            kept.pop(file).unlink()                                     # it was the same: nothing to look at
    tools = _tools_beside(place, name)
    where.mkdir(parents=True, exist_ok=True)
    binding_file = where / BINDING
    binding = json.loads(binding_file.read_text(encoding="utf-8")) if binding_file.is_file() else {}
    # each path whole: an agent that works in the project may move the list with its folder, and a path told from where the
    # list lies would then name another program
    binding.setdefault("agents", {})[name] = {"launcher": str(launcher), "folder": str(folder)}
    if make_default or binding.get("default") not in binding["agents"]:
        binding["default"] = name
    from ccmarket.onewriter import write_whole
    write_whole(binding_file, binding)
    _keep_yes(folder, {name: sums[name] for name, names in brings.items() if _linked_words(name, names)})
    return {"ok": True, "name": name, "folder": str(folder), "launcher": str(launcher), "settings": str(settings),
            "binding": str(binding_file), "default": binding["default"], "build_tool": build_tool, "own_settings": brings, "tools": tools,
            "not_looked_into": [*sorted(NOT_LOOKED_IN), "folders that a link outside its .claude leads to"],
            "desk": str(desk) if desk else None,
            "kept_beside": [str(copy) for copy in kept.values()],
            "note": " · ".join(filter(None, [
                _silent(folder),
                "its .claude/settings.local.json counts for nothing in its sessions: what is to hold goes into .claude/settings.json"
                if Folder(folder).local_settings.is_file() else None,
                "its CLAUDE.local.md isn't read in its sessions: what it is to know goes into its CLAUDE.md"
                if (folder / "CLAUDE.local.md").is_file() else None,
                *(f"{shown(page)}: the command in its text won't run here; write it as a step the agent does" for page in _texts_that_run(folder)[:12]),
                f"in the heads of its pages stand fields that Claude Code does nothing with today: {', '.join(map(shown, strange[:12]))}"
                if (strange := _fields_not_known(folder)) else None,
                f"{binding_file} holds whole paths of this machine, the home folder's name among them: keep it out of git"
                if scope == "project" else None,
                f"what stood here is kept beside, as {', '.join(copy.name for copy in kept.values())}: it was changed by hand, or left by an "
                f"earlier version with no sign by which to tell" if kept else None])) or None}


def _read(file: Path):
    try:
        return json.loads(file.read_text(encoding="utf-8"))
    except ValueError:
        return None


def _differs(file: Path, told: dict | None) -> str:
    """What of a settings file differs from what was written, by name: `permissions.allow`, `model`."""
    now = _read(file)
    if not isinstance(now, dict) or not isinstance(told, dict):
        return " (it is no settings file any more)" if now is None else ""

    def names(a, b, at=""):
        if isinstance(a, dict) and isinstance(b, dict):
            return [n for k in sorted({*a, *b}) for n in names(a.get(k), b.get(k), f"{at}.{k}" if at else k)]
        return [] if a == b else [at]
    return f" ({', '.join(names(now, told))})"


def _homes() -> set[Path]:
    """The user's home, and the one their account has where `HOME` names another: a program given a home of its own, as a
    test or a sandboxed run is, still stands on the disk where the real one is a folder above it."""
    homes = {Path.home().resolve()}
    try:
        homes.add(Path(pwd.getpwuid(os.getuid()).pw_dir).resolve())
    except (AttributeError, KeyError, OSError):          # no account's record to read
        pass
    return homes


def find_binding(*starts: Path) -> Path | None:
    """The binding a call uses: the first `.claude/chaincompiler-agents.json` in a start folder or a folder above
    it, else the one in the user's configuration folder. The home folder's `.claude/` is never a project's, nor is
    the account's own home's where `HOME` names another: it is the user's configuration folder unless
    `CLAUDE_CONFIG_DIR` names another, and the user's binding is the one in the configuration folder `config_dir` names,
    and no folder above the home holds a project of the user's."""
    homes = _homes()
    home_configs = {(home / ".claude").resolve() for home in homes}
    above_home = {d for home in homes for d in (home, *home.parents)}
    for start in starts:
        for d in (start, *start.parents):
            if Folder(d).devdir.resolve() in home_configs or d.resolve() in above_home:
                continue
            f = Folder(d).devdir / BINDING
            # its very name: a disk that takes other capitals for the same file would read one the agent may write
            if f.is_file() and f in Folder(f.parent).entries():
                return f
    f = config_dir() / BINDING
    return f if f.is_file() else None


def _bound(project: Path, name: str | None) -> tuple[Path, str, Path, Path]:
    """The binding a call from here finds, and of the agent it names: its name, its launcher and its folder."""
    binding_file = find_binding(Path.cwd().resolve(), project)
    if binding_file is None:
        raise Refused("no agent is bound — seat one first (`chaincompiler agent seat <its folder>`)")
    binding = json.loads(binding_file.read_text(encoding="utf-8"))
    name = name or binding.get("default")
    agent = (binding.get("agents") or {}).get(name)
    at = lambda p: (binding_file.parent / p).resolve() if not Path(p).is_absolute() else Path(p)
    if not agent or not at(agent["launcher"]).is_file():
        raise Refused(f"the binding {binding_file} holds no launcher for {name!r} — seat the agent where it is now "
                      f"(`chaincompiler agent seat <its folder>`)")
    return binding_file, name, at(agent["launcher"]), at(agent.get("folder", ""))


def _held(lock) -> bool:
    """Whether another call holds the agent."""
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return True
    return False


def _is_held(file: Path) -> bool:
    if fcntl is None or not file.is_file():
        return False
    with file.open() as lock:                             # to read: an agent asks this too, and may write beside no other
        try:
            fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)      # shared, so that two who look at once do not take each other for a call
        except BlockingIOError:
            return True
    return False


# how a launcher is started: it is handed the call's lock as its ninth open file, a number every shell can close, so the agent counts as at work until its
# launcher has ended, also when the program that called it was ended first
_HANDS_ON = "import os, sys; n = int(sys.argv[1]); n == 9 or (os.dup2(n, 9), os.close(n)); os.execv(sys.argv[2], sys.argv[2:])"


def state(*, project: str | Path | None = None, name: str | None = None) -> dict:
    """How the newest call of a bound agent stands, asked by anybody at any time, and starting nothing: `state` and `wants`
    as `chainaios.asked` tells them; since when, and how many seconds ago the agent last said anything. Nothing that was said is told
    here before the call has ended and its keys are taken out: Claude Code's own word for an error, and where the transcript is.
    The agent is at work while its launcher holds `.lock`, whoever called it, and somebody waits for it while a caller holds `.waits`: both are let go by the system
    itself when the one who holds them ends, however that is."""
    _, name, launcher, _ = _bound(Path(project or os.getcwd()).expanduser().resolve(), name)
    runs = launcher.parent / f".{name}.calls"
    held = _is_held(runs / ".lock")
    now = _read(runs / NOW) if (runs / NOW).is_file() else None
    newest = max(runs.glob("*.jsonl"), default=None)           # each is named by the second its call began in
    began = lambda file: Path(file).name.split("-")[0]
    # a version before 0.8.11 writes a transcript and no word beside it: one that came after the last word is a call it doesn't tell of
    ours = isinstance(now, dict) and (newest is None or began(newest) <= began(now["transcript"]))
    if not ours or held and now.get("state") != "going":
        if held:
            return {"agent": name, "state": "going", "why": None, "error": None, "wants": [],
                    "transcript": None if ours or newest is None else str(newest)}
        if newest is None:
            return {"agent": name, "state": "none", "wants": []}
        return {"agent": name, "state": "unknown", "error": None, "wants": [], "transcript": str(newest),
                "why": "an earlier version of ChainCompiler made the newest call, and kept no word of how it ended; what was said is in "
                       "its transcript"}
    stood = dict(now)
    now.pop("group", None)                                 # a call of 0.8.11's own drafts left one
    if now.get("state") != "going":
        return {"agent": name, **now}
    transcript = Path(now["transcript"])
    told = heard(transcript)
    waited = held and _is_held(runs / ".waits")
    if not waited and _read(runs / NOW) != stood:          # it ended while this looked
        return state(project=project, name=name)
    if held and not waited:                                # the calling program ended first
        now["state"] = "left"
    elif not held:                                         # and the agent since
        now["state"] = ended(0, told, 0)["state"] if told["final"] else "failed"
        if now["state"] == "failed":
            now["why"] = ("it failed after the program that called it had ended; what was said is in its transcript" if told["final"]
                          else "the program that called it was ended, and the agent with it")
    quiet = round(time.time() - transcript.stat().st_mtime) if transcript.is_file() else None
    return {"agent": name, **now, "error": told["error"], "wants": [{**want, "say": None} for want in told["wants"]], "quiet_seconds": quiet}


def call(task: str, *, project: str | Path | None = None, name: str | None = None, timeout: int = 3600,
         model: str | None = None, at: str | None = None, key_from: str | None = None,
         login_to: tuple[str, ...] | list[str] = ()) -> dict:
    """Hand a bound agent a task and return what it made: `ok` (its last result event, a success), its result, the
    files made, changed and removed in the project, the notes it wrote in its own `kb/`, the binding used and its
    transcript, kept beside the agent. When the project carries a done-check (`done.py`), the check is run once the
    agent has ended and the report's `done` is its answer — the check as it stood before the agent had the project;
    `done` is None for a project with no check. `notices` says what the start held back. `agents_made` names each agent the run made, one it made again among
    them, and `record_error` says why the user's record of made agents could not take them, None when it did. `model` names the
    model, `at` the address it is reached at and `key_from` the variable of the caller's that holds the key for that address;
    left out, the agent's own choice stands. `model` in the report is the one that answered, by its own word, `model_asked` the
    one asked for, `reached` where it was and by whose word; `state`, `why`, `error` and `wants` are how the call ended
    (`chainaios.asked`). Refuses a project
    that holds the agent's place or lies inside its folder, and a call that would send the caller's login or key to an address it does
    not belong to, unless `login_to` names that address (`chainaios.reached`)."""
    project = Path(project or os.getcwd()).expanduser().resolve()
    if project.exists() and not project.is_dir():
        raise Refused(f"the project {project} is not a folder")
    if not project.exists() and not project.parent.is_dir():
        raise Refused(f"there is no folder {project.parent} to make the project {project.name} in")
    binding_file, name, launcher, folder = _bound(project, name)
    place = launcher.parent
    under = os.environ.get(UNDER_ENV)
    if under and Path(under).resolve() not in launcher.resolve().parents:
        raise Refused(f"the launcher {launcher} lies outside {under}, and {UNDER_ENV} lets no agent be started from there; "
                      f"{binding_file} names it")
    why = _no_project(project, folder) or _changed_since(folder)
    if why:
        raise Refused(why)
    why = told_wrong(model, at, key_from)
    if why:
        raise Refused(why)
    env, reached, why, wants = look(folder, {k: os.environ[k] for k in (*BASE_ENV, *AUTH_ENV) if k in os.environ}, tuple(login_to),
                                    project=project, model=model, at=at, key_from=key_from)
    if why:
        raise Refused(why, wants)
    told = notices(folder, project, env)
    project.mkdir(exist_ok=True)

    if fcntl is None:
        raise Refused("calling a seated agent needs a POSIX system: its launcher is a shell script")
    runs = place / f".{name}.calls"
    runs.mkdir(exist_ok=True)
    runs.chmod(0o700)                                      # what was asked and answered is the caller's alone
    lock = (runs / ".lock").open("w")
    for wait in (0.05, 0.1, 0.2, None):                    # `state` holds it for a moment when it looks
        if not _held(lock):
            break
        if wait is None:
            raise Busy(f"{name} is still at work on another call — one call at a time per agent; `chaincompiler agent state` "
                       "says how it stands")
        time.sleep(wait)
    waits = (runs / ".waits").open("w")                    # held as long as this program is there to be answered
    fcntl.flock(waits, fcntl.LOCK_EX)
    transcript = runs / f"{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{uuid.uuid4().hex[:8]}.jsonl"
    now = {"state": "going", "since": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "project": str(project),
           "transcript": str(transcript), "reached": reached}
    from ccmarket.onewriter import write_whole
    write_whole(runs / NOW, now)                           # before the project is looked through, which can take a while
    env |= {PROJECT_ENV: str(project), TRANSCRIPT_ENV: str(transcript)}
    if login_to:                                           # the launcher asks again, whoever starts it
        env[LOGIN_TO_ENV] = " ".join(login_to)
    if os.environ.get("CHAINCOMPILER_AIOS_RECORD"):    # where the caller keeps its record: the launcher carries to it
        env["CHAINCOMPILER_AIOS_RECORD"] = os.environ["CHAINCOMPILER_AIOS_RECORD"]

    from .done import FILE as DONE_FILE, read_check, run_check
    # the check is read before the agent has the project: what it leaves in the file changes nothing the call runs
    check_before, check_was_there = read_check(project), (project / DONE_FILE).exists()
    kb = folder / "kb"
    before, kb_before = Folder(project).sums(NOT_LOOKED_IN), Folder(kb).sums(NOT_LOOKED_IN) if kb.is_dir() else {}
    made_before = [(r["root"], r.get("at")) for r in read_record(kb / MADE)]
    cmd = [str(launcher), "-p", task, "--output-format", "stream-json", "--verbose", *(["--model", model] if model else [])]
    with transcript.open("x") as out:
        proc = subprocess.Popen([sys.executable, "-I", "-S", "-c", _HANDS_ON, str(lock.fileno()), *cmd], cwd=project, env=env, stdin=subprocess.DEVNULL, stdout=out,
                                stderr=subprocess.STDOUT, start_new_session=True, pass_fds=(lock.fileno(),))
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
    after, kb_after = Folder(project).sums(NOT_LOOKED_IN), Folder(kb).sums(NOT_LOOKED_IN) if kb.is_dir() else {}
    # this run's, never an earlier run's: a row that was not there, or one whose agent was made again since
    made = [r for r in read_record(kb / MADE) if is_aios(r["root"]) and (r["root"], r.get("at")) not in made_before]
    record_error = unread(kb / MADE)
    try:                                   # what the agent made, on the user's record (its launcher carries it too;
        carry(kb / MADE)                   # a row is kept once, by its folder)
    except OSError as exc:
        record_error = str(exc)

    tidy(folder, transcript, env)
    said = heard(transcript)
    final, stands = said["final"], {**ended(code, said, timeout), "error": said["error"], "wants": said["wants"]}
    ok = stands["state"] == "answered"
    write_whole(runs / NOW, {**now, **stands})             # while both locks are held, so no newer call's word is written over
    waits.close()
    lock.close()
    if check_before is not None:
        done = run_check(project, check=check_before["check"], task=str(check_before.get("task") or ""))["done"]
    else:                                  # none was set, or one that could not be read: not done, or nothing said
        done = False if check_was_there else None
    return {"ok": ok, **stands, "done": done, "agent": name, "exit": code, "result": final.get("result"),
            "model": said["model"], "model_asked": said["model_asked"], "reached": reached,
            "files_made": sorted(p for p in after if p not in before),
            "files_changed": sorted(p for p in after if p in before and after[p] != before[p]),
            "files_removed": sorted(p for p in before if p not in after),
            "kb_notes": sorted(p for p in kb_after if kb_before.get(p) != kb_after[p] and p != MADE),
            "agents_made": sorted(r["root"] for r in made), "record_error": record_error,
            "project": str(project), "binding": str(binding_file), "transcript": str(transcript),
            "notices": told, "cost_usd": final.get("total_cost_usd")}
