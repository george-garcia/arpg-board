"""George's records: decisions (why, and when) and the board's settings. Rules are board/rules.py."""
from __future__ import annotations

import contextlib, contextvars, datetime, json, os, re, shlex, shutil, subprocess, threading, time

from board import tasks
from board.store import Refused, Store, now

# The models each engine runs, by the name its command line takes: a new model is one line. Every role runs on Claude
# until engines are built (adr/0033), which adds each engine's list.
MODELS = {"claude": ("claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5", "claude-fable-5-2")}
EFFORTS = ("low", "medium", "high", "xhigh", "max")
DEV = "~/dev"                  # where the page looks for the folders a folder setting may name
PAGES = "Docs/Reference"       # where the page looks for the game's pages
CHECKS_FRESH = 600             # seconds the check names read from GitHub are kept before they are read again
CHECKS_RETRY = 60              # and, when GitHub could not be read, before it is tried again
CHECKS_WAIT = 20               # seconds board settings waits for GitHub's check names before it uses those kept before
_CACHE_LOCK = threading.Lock()
_DECIMAL = re.compile(r"[0-9]+(\.[0-9]*)?|\.[0-9]+")


class Kind:
    """What values a setting takes. problem() is why a value is not one of them ("" when its choices say it all), or
    None when it is; takes() says what it takes; view() is what the page draws its control from; normal() is the value
    as it is kept."""
    name = ""
    def problem(self, store: Store, v: str) -> str | None: raise NotImplementedError
    def takes(self, store: Store) -> str: raise NotImplementedError
    def view(self, store: Store, value: str) -> dict: return {}
    def normal(self, v: str) -> str: return v


class Choice(Kind):
    name = "choice"
    def __init__(self, *choices: str): self.choices = choices
    def problem(self, store, v): return None if v in self.choices else ""
    def takes(self, store): return "one of: " + ", ".join(self.choices)
    def view(self, store, value): return {"choices": list(self.choices)}


class Model(Choice):
    """One of the models of an engine."""
    name = "model"
    def __init__(self, engine: str = "claude"): self.engine = engine; super().__init__(*MODELS[engine])
    def takes(self, store): return "one of %s's models: %s" % (self.engine, ", ".join(self.choices))


class Number(Kind):
    """A whole number (or a decimal) from least to most, or above a bound; and, where it allows one, a word besides."""
    name = "number"
    def __init__(self, least: int | None = None, most: int | None = None, above: float | None = None, decimal: bool = False, word: str | None = None):
        self.least, self.most, self.above, self.decimal, self.word = least, most, above, decimal, word
    def problem(self, store, v):
        if self.word and v == self.word: return None
        if not (_DECIMAL if self.decimal else re.compile("[0-9]+")).fullmatch(v): return "it is not %s" % ("a number" if self.decimal else "a whole number")
        n = float(v)
        if (self.least is not None and n < self.least) or (self.most is not None and n > self.most) or (self.above is not None and n <= self.above): return ""
        return None
    def takes(self, store):
        what = "a number" if self.decimal else "a whole number"
        if self.above is not None: what += " above %s" % self.above
        elif self.most is not None: what += " from %s to %s" % (self.least, self.most)
        else: what += ", %s or more" % self.least
        return what + (", or " + self.word if self.word else "")
    def view(self, store, value):
        return {"min": self.least if self.least is not None else self.above, "max": self.most, "step": "any" if self.decimal else 1, "word": self.word}


class Prices(Kind):
    """Dollars per million tokens of input, cached input and output: three numbers, kept as "a b c"."""
    name = "prices"
    PARTS = ("input", "cached input", "output")
    def problem(self, store, v):
        p = v.split()
        return None if len(p) == 3 and all(_DECIMAL.fullmatch(x) for x in p) else ""
    def takes(self, store): return "three numbers, 0 or more, with spaces between: dollars per million tokens of input, cached input and output"
    def view(self, store, value):
        p = value.split()
        return {"parts": list(self.PARTS), "values": p if len(p) == 3 else ["", "", ""]}
    def normal(self, v): return " ".join(v.split())


def _check_list(v: str) -> list[str]:
    out = []
    for c in v.split(","):
        if c.strip() and c.strip() not in out: out.append(c.strip())
    return out


class Checks(Kind):
    """CI checks, each one GitHub has reported on the repo's recent commits; or none. Order and spaces don't matter."""
    name = "checks"
    def __init__(self, repo: str): self.repo = repo          # "game" or "board": whose checkout's GitHub repo runs them
    def allowed(self, store: Store) -> tuple[list[str], str | None]:
        """The names a value may hold, and why GitHub could not be read: then the ones set now stay allowed."""
        names, err = check_names(store, self.repo + "_repo")
        if err: names = [c for c in _check_list(setting(store, self.repo + "_checks")) if c != "none"]
        return names, err
    def problem(self, store, v):
        if v.strip() == "none": return None
        want = _check_list(v)
        if not want: return ""
        names, err = self.allowed(store)
        bad = [c for c in want if c not in names]
        if not bad: return None
        return "%s: %s" % ("not among the checks set now" if err else "GitHub has reported no such check on the %s's repo" % self.repo, ", ".join(bad))
    def takes(self, store):
        names, err = self.allowed(store)
        if err: return "none, or the checks set now, with commas between (%s): %s" % (err, ", ".join(names) or "none are set")
        return "none, or checks GitHub has reported on the %s's repo, with commas between: %s" % (self.repo, ", ".join(names) or "it has reported none")
    def view(self, store, value):
        names, err = self.allowed(store)
        return {"choices": names, "set": [] if value.strip() == "none" else _check_list(value), "unread": err}
    def normal(self, v): return "none" if v.strip() == "none" else ", ".join(_check_list(v))


class Folder(Kind):
    """A folder that exists, given as /path or ~/path (kept as given); for a checkout, a git checkout; or none where allowed."""
    name = "folder"
    def __init__(self, git: bool = False, none: bool = False): self.git, self.none = git, none
    def problem(self, store, v):
        if self.none and v == "none": return None
        if not _is_path(v): return "a folder is given as /path or ~/path"
        p = os.path.expanduser(v)
        if not os.path.isdir(p): return "there is no folder %s" % p
        if self.git and not os.path.exists(os.path.join(p, ".git")): return "%s is not a git checkout" % p
        return None
    def takes(self, store):
        return "%s, as /path or ~/path%s" % ("a git checkout that exists" if self.git else "a folder that exists", ", or none" if self.none else "")
    def view(self, store, value):
        dev = os.path.expanduser(DEV)
        try: names = sorted(n for n in os.listdir(dev) if not n.startswith("."))
        except OSError: names = []
        out = [DEV + "/" + n for n in names if os.path.isdir(os.path.join(dev, n)) and (not self.git or os.path.exists(os.path.join(dev, n, ".git")))]
        here = [x for x in out if value != "none" and os.path.expanduser(x) == os.path.expanduser(value)]
        if here: out[out.index(here[0])] = value                  # the current value as George gave it
        elif value != "none": out.insert(0, value)
        return {"choices": out + (["none"] if self.none else [])}


def _game_git(store: Store, *args: str) -> str | None:
    """What git says in the game's checkout, or None when it fails."""
    from board import workspace
    try: return workspace.git(path_setting(store, "game_repo") or "", *args)
    except (workspace.GitFailed, Refused, OSError): return None


class GamePage(Kind):
    """A file of the game repo at main, as the board's copy of the game has it, named by its path inside the repo."""
    name = "game page"
    def problem(self, store, v):
        from board import workspace
        if not _is_inside(v): return "a page is named by its path inside the game repo, such as Docs/Reference/PoE2CopyWork.md"
        return None if _game_git(store, "cat-file", "-t", workspace.MAIN + ":" + v) == "blob" else "the game repo has no file %s at main" % v
    def takes(self, store): return "a file of the game repo at main, by its path inside it, such as a page under " + PAGES
    def view(self, store, value):
        from board import workspace
        pages = [p for p in (_game_git(store, "ls-tree", "-r", "--name-only", workspace.MAIN, "--", PAGES) or "").splitlines() if p.endswith(".md")]
        if not pages: return {"choices": [], "typed": True}       # the game's pages could not be listed: the page gives a typed field
        return {"choices": pages if value in pages else [value] + pages, "typed": False}


_ASSIGN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")


def _bash(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", *args], capture_output=True, text=True, timeout=10)


class Command(Kind):
    """A command bash can read (batch runs it with bash -c) whose first word, after any NAME=value, is a shell builtin
    or keyword, a program on the PATH, or a file in the game checkout or a path (/x, ~/x) that can be run; or none. A
    first word that holds a variable or a $(...) is expanded only when it runs, so it is taken as it is."""
    name = "command"
    def problem(self, store, v):
        if v == "none": return None
        try:
            lex = shlex.shlex(v, posix=True, punctuation_chars=True); lex.whitespace_split = True
            words = list(lex)
        except ValueError: return "its quotes are not closed"
        if not words: return ""
        p = _bash("-n", "-c", v)
        if p.returncode != 0: return "bash can't read it: %s" % (p.stderr.strip().splitlines() or ["syntax error"])[-1]
        words = [w for w in words if w not in ("(", "((")]
        while words and _ASSIGN.match(words[0]): words.pop(0)
        if not words: return None                               # only NAME=value: bash reads it, and it does nothing harmful
        word = words[0]
        if _bash("-c", 'type -t -- "$1"', "_", word).stdout.strip() in ("builtin", "keyword"): return None
        if "$" in word or "`" in word: return None            # $UNITY, "$HOME/x" or $(...): bash expands it only when it runs
        first = os.path.expanduser(word)                       # ~/x and ~george/x, as bash expands them
        if "/" not in first or os.path.isabs(first):
            if shutil.which(first): return None
            if os.path.isfile(first): return "its first word, %s, is a file that can't be run: it is not executable" % word
        else:
            game = path_setting(store, "game_repo"); f = os.path.join(game or "", first)
            if game and os.path.isfile(f):
                if os.access(f, os.X_OK): return None
                return "its first word, %s, is a file in the game checkout that can't be run: it is not executable (start it with bash %s)" % (word, word)
        return "its first word, %s, is not a shell builtin, a program on the PATH nor a file in the game checkout" % word
    def takes(self, store): return "a command bash can read whose first word, after any NAME=value, is a shell builtin, a program on the PATH, or a file in the game checkout or a /path or ~/path that can be run; or none"


class Ledgers(Kind):
    name = "ledgers"
    def problem(self, store, v):
        from board import ledgers
        return None if ledgers.LEDGERS.match(v) else ""
    def takes(self, store): return "the ledgers as name:letters, with spaces between, such as rendering:R monsters:L"


# name: (default, what it is, its kind: what values it takes)
SETTINGS = {
    "seats":            ("3", "sessions at once", Number(1, 8)),
    "wip_limit":        ("seats", "tasks in flight at once: started and not yet closed, through review, fixes, batch and landing. A number, or seats for as many as there are seats", Number(1, 20, word="seats")),
    "context_warn":     ("150000", "tokens of context at which a session is told to wrap up", Number(20000)),
    "context_stop":     ("200000", "tokens of context by which a session must have stopped", Number(20000)),
    "review_rounds":    ("5", "review rounds before a task is flagged for George", Number(1, 20)),
    "ci_fixes":         ("2", "fix tasks a pull request whose CI fails, on its own or alone in a batch, is sent before it waits for George", Number(0, 10)),
    "reviewer":         ("codex", "which reviewer reads pull requests: codex or neon", Choice("codex", "neon")),
    "codex_prices":     ("2 0.10 10", "what codex's model costs at list prices, in dollars per million tokens: input, cached input and output, with spaces between. A review's cost is its tokens at these prices", Prices()),
    "neon_prices":      ("3 0.15 15", "what neon's model costs at list prices, in dollars per million tokens: input, cached input and output, with spaces between", Prices()),
    "autopilot":        ("off", "whether autopilot may start tasks: on or off", Choice("on", "off")),
    "day_spend_cap":    ("none", "dollars, at list prices, the day's runs may cost before autopilot starts nothing more that day (the day as this machine's clock has it); or none", Number(above=0, decimal=True, word="none")),
    "batch":            ("on", "whether the board lands reviewed pull requests itself, in batches: on or off", Choice("on", "off")),
    "batch_size":       ("4", "pull requests in one batch", Number(1, 12)),
    "game_checks":      ("Core rules (.NET), All suites (Unity EditMode and PlayMode)", "the checks CI must pass on a batch in the game repo, by name, with commas between; or none", Checks("game")),
    "board_checks":     ("none", "the checks CI must pass on a batch in the board's repo; or none", Checks("board")),
    "game_generate":    ("none", "a command a batch in the game repo runs on its merged result before CI, in a game checkout the board keeps for it, holding batch Unity; what it writes goes into the batch's generated commit. Or none", Command()),
    "batch_takes":      ("all", "whose reviewed pull requests a batch takes: all, or autopilot (only what autopilot started)", Choice("all", "autopilot")),
    "stalled_minutes":  ("10", "minutes of silence before a session counts as stalled", Number(1)),
    "game_repo":        ("~/dev/ARPG", "the game's checkout that task workspaces are made from", Folder(git=True)),
    "board_repo":       ("~/dev/arpg-board", "the board's own checkout, for tasks that change the board or a skill", Folder(git=True)),
    "workspaces":       ("~/dev/arpg-workspaces", "the folder task workspaces are made in", Folder()),
    "editor_checkout":  ("none", "the game checkout the open Unity Editor uses, or none", Folder(git=True, none=True)),
    "ledgers":          ("rendering:R monsters:L zone-generation:L player:L", "the PoE2 ledgers the board writes into the game from their entries, each as name:letters, the letters that start its new entries' names, with spaces between", Ledgers()),
    "copy_page":        ("Docs/Reference/PoE2CopyWork.md", "the copy-work page, inside the game repo", GamePage()),
    "design_page":      ("Docs/Reference/PoE2DesignWork.md", "the design-work page, inside the game repo", GamePage()),
    "usage_stop":       ("99", "the share of a Claude usage window, in percent, at which the board stops everything: no session starts and the running ones are stopped, each to resume its own session once the window resets. Or none: only the plan's own refusal stops it", Number(1, 100, word="none")),
    "task_spend_cap":   ("25", "dollars one session may spend, at list prices", Number(above=0, decimal=True)),
    "max_turns":        ("400", "turns one session may take", Number(5)),
    "helper_sessions":  ("4", "helper sessions one session may start", Number(0, 20)),
    "sandbox":          ("off", "whether a session's shell commands are shut inside Claude Code's sandbox: on or off (off: they are judged one by one, as on the old board)", Choice("on", "off")),
    "sandbox_sockets":  ("open", "whether the sandbox blocks Unix sockets: blocked, or open where the machine can't run that filter", Choice("open", "blocked")),
    "model":            ("claude-opus-5-5", "the model every role's sessions use, unless the role has its own", Model("claude")),
    "effort":           ("medium", "how hard every role's sessions think, unless the role has its own: low, medium, high, xhigh or max", Choice(*EFFORTS)),
}

# A role's own model or effort is the setting "model.<role>" or "effort.<role>". Where George has set none, these
# stand: the roles that make assets think harder (his defaults on the old board, 2 Dec 2026).
ROLE_DEFAULTS = {"effort": {r: "high" for r in ("lighting", "environment-art", "technical-art", "character-art", "animation", "vfx")},
                 "model": {}}


def _engine(role: str) -> str:
    """The engine a role's sessions run on: Claude for every role until engines are built (adr/0033)."""
    return "claude"


def _is_path(v: str) -> bool: return v.startswith(("/", "~/")) and ".." not in v.split("/")
def _is_inside(v: str) -> bool: return bool(v.strip()) and not v.startswith(("/", "~")) and ".." not in v.split("/")


def _read_checks(path: str) -> list[str]:
    """The names of the checks GitHub has reported on a checkout's repo: on the last commits of main, and on its recent
    pull requests."""
    gh = os.environ.get("BOARD_GH", "gh")
    def call(*args):
        p = subprocess.run([gh, *args], cwd=path, capture_output=True, text=True, timeout=30)
        if p.returncode != 0: raise OSError((p.stderr or p.stdout).strip()[-300:] or "gh %s failed" % args[0])
        return json.loads(p.stdout or "null")
    names = set()
    for pr in call("pr", "list", "--state", "all", "--limit", "20", "--json", "statusCheckRollup") or []:
        names |= {c.get("name") or c.get("context") for c in pr.get("statusCheckRollup") or []}
    for commit in (call("api", "repos/{owner}/{repo}/commits?sha=main&per_page=3") or [])[:3]:
        runs = call("api", "repos/{owner}/{repo}/commits/%s/check-runs?per_page=100" % commit["sha"]) or {}
        names |= {r.get("name") for r in runs.get("check_runs") or []}
    return sorted(n for n in names if n and "," not in n and "${{" not in n)   # a name GitHub left unexpanded is no check a batch can wait for


def check_names(store: Store, repo_setting: str) -> tuple[list[str], str | None]:
    """The checks GitHub has reported on the repo of the checkout a setting names, kept on this machine for some
    minutes; and None, or why GitHub could not be read."""
    try: path = path_setting(store, repo_setting)
    except Refused as e: return [], "the list could not be read: %s" % e
    if not path or not os.path.isdir(path): return [], "the list could not be read: the %s setting names no folder" % repo_setting
    return checks_at(path)


def _checks_cache() -> str:
    from board import locks
    return os.path.join(locks.state_dir(), "check-names.json")


def _kept_checks() -> dict:
    try:
        with open(_checks_cache()) as f: return json.load(f)
    except (OSError, ValueError): return {}


def _refresh_checks(path: str, done: threading.Event) -> None:
    """Read a checkout's check names from GitHub and keep them; done is set, with what was read, when it ends."""
    try:
        try: names, err = _read_checks(path), None
        except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.TimeoutExpired) as e:
            names, err = [], "the list could not be read from GitHub: %s" % (str(e).strip() or type(e).__name__)
        done.got = (names, err)
        with _CACHE_LOCK:
            kept = _kept_checks(); kept[path] = {"at": time.time(), "names": names, "error": err}
            cache = _checks_cache()
            with open(cache + ".%d" % os.getpid(), "w") as f: json.dump(kept, f)
            os.replace(cache + ".%d" % os.getpid(), cache)
    except OSError: pass                                     # the cache could not be written: what was read is still given
    finally:
        with _CACHE_LOCK: _READING.pop(path, None)
        done.set()


_READING: dict[str, threading.Event] = {}            # the reads from GitHub under way in this process, by checkout
_CHECKS_BY: contextvars.ContextVar[float | None] = contextvars.ContextVar("checks_by", default=None)


@contextlib.contextmanager
def checks_wait(seconds: float):
    """Within it, a read of the check names from GitHub is waited for only until seconds from now; past that, the
    names kept before are used, however old, and the read goes on in the background for the next time. The page
    uses it, so a slow GitHub never holds up the Settings view."""
    token = _CHECKS_BY.set(time.monotonic() + seconds)
    try: yield
    finally: _CHECKS_BY.reset(token)


def read_checks_ahead(store: Store) -> None:
    """Start reading the check names of the game's and the board's repo, both at once, without waiting for either:
    what reads them next waits for the read under way rather than starting its own, one after the other."""
    folders = []
    for repo in ("game_repo", "board_repo"):
        try: f = path_setting(store, repo)
        except Refused: continue
        if f and os.path.isdir(f) and f not in folders: folders.append(f)
    with checks_wait(0):
        for f in folders: checks_at(f)


def checks_at(path: str) -> tuple[list[str], str | None]:
    """check_names, for a checkout's folder. One read of a checkout is under way at a time: a second caller waits
    for it rather than starting its own."""
    got = _kept_checks().get(path)
    if got and time.time() - got["at"] < (CHECKS_RETRY if got["error"] else CHECKS_FRESH): return got["names"], got["error"]
    with _CACHE_LOCK:
        done = _READING.get(path)
        if done is None:
            done = _READING[path] = threading.Event()
            threading.Thread(target=_refresh_checks, args=(path, done), daemon=True).start()
    by = _CHECKS_BY.get()
    if done.wait(None if by is None else max(0.0, by - time.monotonic())) and hasattr(done, "got"): return done.got
    if got: return got["names"], got["error"]               # the names read before, while a new read goes on
    return [], "the list is still being read from GitHub; open Settings again in a minute for it"


def path_setting(store: Store, name: str) -> str | None:
    """A setting that names a folder, with ~ opened out. None when it is set to none."""
    v = setting(store, name)
    return None if v == "none" else os.path.expanduser(v)


def _next_decision(cur) -> str:
    cur.execute("SELECT COALESCE(MAX(CAST(SUBSTRING(id, 3) AS UNSIGNED)), 0) + 1 AS n FROM decisions")
    return "d-%d" % cur.fetchone()["n"]


def decide(store: Store, title: str, words: str, reason: str | None = None, on: str | None = None, source: str | None = None) -> str:
    """Record a decision: George's words, the date, the reason. Never read as an instruction."""
    title = tasks._text("the decision's title", title); words = tasks._text("George's words (--words)", words)
    try: day = datetime.date.fromisoformat(on) if on else now().date()
    except ValueError: raise Refused("the date must look like 2026-12-07")
    with store.change("decision.new", title=title) as (cur, d):
        did = _next_decision(cur)
        cur.execute("INSERT INTO decisions (id, decided_on, title, words, reason, source, created_at) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (did, day, title, words, reason, source, now()))
        d["decision"] = did
    return did


def _role_name(name: str) -> tuple[str, str] | None:
    """("model" or "effort", role) when a setting's name is a role's own, such as effort.lighting."""
    from board import roster
    field, _, role = name.partition(".")
    if field not in ROLE_DEFAULTS or not role: return None
    roles = roster.load()
    if role not in roles or roles[role]["status"] == "person":
        raise Refused("%r is not a role that runs sessions. The roles are: %s" % (role, ", ".join(sorted(r for r in roles if roles[r]["status"] != "person"))))
    return field, role


def _unknown(name: str) -> Refused:
    return Refused("there is no setting %r. The settings are: %s; and model.<role> and effort.<role>" % (name, ", ".join(SETTINGS)))


def setting(store: Store, name: str) -> str:
    own = _role_name(name) if "." in name else None
    if not own and name not in SETTINGS: raise _unknown(name)
    row = store.one("SELECT value FROM settings WHERE name = %s", name)
    if row and row["value"] != "inherit": return row["value"]
    if not own: return SETTINGS[name][0]
    return ROLE_DEFAULTS[own[0]].get(own[1]) or setting(store, own[0])


def role_settings(store: Store, role: str) -> dict:
    """The model and effort a role's sessions run with, and whether each is the role's own or the one for every role."""
    out = {}
    for field in ("model", "effort"):
        row = store.one("SELECT value FROM settings WHERE name = %s", "%s.%s" % (field, role))
        own = (row and row["value"] != "inherit") or role in ROLE_DEFAULTS[field]
        out[field] = setting(store, "%s.%s" % (field, role)); out[field + "_own"] = bool(own)
    return out


def kind_of(name: str) -> tuple[Kind, bool]:
    """A setting's kind, and whether it may be inherit too: a role's own model or effort takes the kind of the one for
    every role, of the role's engine, or inherit."""
    own = _role_name(name) if "." in name else None
    if own: return (Model(_engine(own[1])) if own[0] == "model" else SETTINGS["effort"][2]), True
    if name not in SETTINGS: raise _unknown(name)
    return SETTINGS[name][2], False


def takes(store: Store, name: str) -> str:
    """What a setting takes, in words: its choices, its range, or what a folder, page, check or command must be."""
    kind, inherit = kind_of(name)
    return kind.takes(store) + (", or inherit" if inherit else "")


def refusal(store: Store, name: str, value: str) -> str | None:
    """Why a setting can't take a value, with what it takes; None when it can."""
    kind, inherit = kind_of(name)
    if inherit and value == "inherit": return None
    why = kind.problem(store, value)
    if why is None: return None
    return "%r is not a value %s can take%s. It takes %s." % (value, name, ": " + why if why else "", takes(store, name))


def not_valid(store: Store, name: str) -> str | None:
    """Why the value a setting holds is not one its kind takes (a check renamed in CI, a model dropped from the list),
    or None. Such a value is still used as it is."""
    kind_of(name)
    row = store.one("SELECT value FROM settings WHERE name = %s", name)
    if "." in name and not row: return None                  # a role's own, never set: its default or the one for every role
    return refusal(store, name, row["value"] if row else setting(store, name))


def view(store: Store, name: str) -> dict:
    """A setting as the page draws it: its value, what it is, its kind with its choices, and whether it is not valid."""
    kind, _ = kind_of(name); value = setting(store, name)
    return {"name": name, "value": value, "about": SETTINGS[name][1], "kind": kind.name, **kind.view(store, value),
            "takes": takes(store, name), "problem": not_valid(store, name)}


def role_view(store: Store, role: str) -> dict:
    """A role's model and effort as the page draws them: each the value George set for the role or inherit, with its
    choices and what inherit gives (the role's default where it has one, else the one for every role)."""
    out = role_settings(store, role)
    for field in ("model", "effort"):
        name = "%s.%s" % (field, role); kind, _ = kind_of(name)
        row = store.one("SELECT value FROM settings WHERE name = %s", name)
        out[field + "_pick"] = row["value"] if row and row["value"] != "inherit" else "inherit"
        out[field + "_inherit"] = ROLE_DEFAULTS[field].get(role) or setting(store, field)      # what inherit gives: the role's default first
        out[field + "_inherit_default"] = role in ROLE_DEFAULTS[field]
        out[field + "_choices"] = ["inherit", *kind.view(store, out[field])["choices"]]
        out[field + "_problem"] = not_valid(store, name)
    return out


def set_setting(store: Store, name: str, value: str) -> str:
    """Change a setting. A value its kind does not take is refused, and nothing is written. Returns the value kept."""
    bad = refusal(store, name, value)
    if bad: raise Refused(bad)
    kind, inherit = kind_of(name)
    if not (inherit and value == "inherit"): value = kind.normal(value)
    if name in ("context_warn", "context_stop"):
        warn, stop = (value, setting(store, "context_stop")) if name == "context_warn" else (setting(store, "context_warn"), value)
        if warn.isdigit() and stop.isdigit() and int(stop) <= int(warn):
            raise Refused("context_stop must stay above context_warn, and this would make context_warn %s and context_stop %s" % (warn, stop))
    was = setting(store, name)
    with store.change("setting.set", name=name, value=value, was=was) as (cur, d):
        cur.execute("REPLACE INTO settings (name, value, changed_at) VALUES (%s, %s, %s)", (name, value, now()))
    return value
