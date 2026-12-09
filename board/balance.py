"""Balance log entries: one record for each change to a balance number or to a maths page, written into the game's
Docs/BalanceLog/ by the batch, never edited by hand. Decision record 0026. Spec: docs/reference/specs/balance.md."""
from __future__ import annotations

import datetime, hashlib, os, re

from board import tasks
from board.store import Refused, Store, now

FOLDER = "Docs/BalanceLog/"
HEADER = ("<!-- Written by the board from its balance log entries (decision record 0026). Don't edit this file: an entry is "
          "added or rewritten with board balance, and the next batch writes it here. -->")
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
HEADING = re.compile(r"^# (BL-[a-z0-9-]+): (.+) \((\d{1,2} [A-Z][a-z]{2} \d{4})\)$")


def get(store: Store, code: str) -> dict:
    e = store.one("SELECT * FROM balance_entries WHERE code = %s OR id = %s", code, code)
    if not e: raise Refused("there is no balance log entry %s" % code)
    return e


def _slug(slug: str) -> str:
    slug = (slug or "").strip()
    if not SLUG.match(slug) or len(slug) > 80: raise Refused("an entry's slug is a few lower-case words joined by hyphens, like freeze-chance-counted-once, not %r" % slug)
    return slug


def _code(cur, task_id: str | None, own: str) -> str:
    """BL-<task id>, BL-<task id>-2 for its second entry, and so on; an entry of no task is named by its own id."""
    stem = "BL-" + (task_id[2:] if task_id and task_id.startswith("t-") else task_id or own[2:])
    for n in range(1, 100):
        code = stem if n == 1 else "%s-%d" % (stem, n)
        cur.execute("SELECT 1 FROM balance_entries WHERE code = %s", (code,))
        if not cur.fetchone(): return code
    raise Refused("%s has too many balance log entries" % stem)


def add(store: Store, title: str, body: str, slug: str, task_id: str | None = None, on: datetime.date | None = None) -> str:
    """A new entry, dated today unless on is given. Returns its code."""
    tasks._text("the entry's title (--title)", title); tasks._text("the entry's body (--body or --body-file)", body)
    if "\n" in title.strip(): raise Refused("an entry's title is one line")
    slug = _slug(slug)
    if task_id: tasks.get(store, task_id)
    with store.change("balance.add", task_id=task_id) as (cur, d):
        eid = store.new_id(cur, "b", "balance_entries"); code = _code(cur, task_id, eid)
        _unique(cur, code, slug)
        cur.execute("INSERT INTO balance_entries (id, code, slug, title, entry_date, body, task_id, created_at, published_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    (eid, code, slug, title.strip(), on or now().date(), body.strip() + "\n", task_id, now(), None if task_id else now()))
        d.update(entry=eid, code=code)
    return code


def _unique(cur, code: str, slug: str) -> None:
    """Refuse an entry whose file another entry is written as already: BL-<task> with the slug 2-x and BL-<task>-2
    with the slug x are both BL-<task>-2-x.md, and one would overwrite the other in the folder."""
    fn = "%s-%s.md" % (code, slug)
    cur.execute("SELECT code FROM balance_entries WHERE CONCAT(code, '-', slug, '.md') = %s", (fn,))
    other = cur.fetchone()
    if other: raise Refused("%s would be written as %s, the file of %s already; give it another slug" % (code, fn, other["code"]))


def rewrite(store: Store, code: str, title: str | None = None, body: str | None = None, by_task: str | None = None) -> None:
    """Change an entry's title or body. A session changes only the entries of the branch it works on, its task's and
    those of the review fixes on it, and only until they are published."""
    e = get(store, code)
    if by_task is not None:
        if not e["task_id"] or _branch(store, e["task_id"]) != _branch(store, by_task):
            raise Refused("%s belongs to %s; a session rewrites only the entries of its own task and of the review fixes on its branch" % (e["code"], e["task_id"] or "George"))
        if e["published_at"]: raise Refused("%s has landed; its entry is history now. Add a new one" % e["task_id"])
    if title is not None:
        tasks._text("the entry's title (--title)", title)
        if "\n" in title.strip(): raise Refused("an entry's title is one line")
    if body is not None: tasks._text("the entry's body (--body or --body-file)", body)
    if title is None and body is None: raise Refused("give a new --title, a new body, or both")
    with store.change("balance.rewrite", task_id=e["task_id"], entry=e["id"], code=e["code"]) as (cur, d):
        cur.execute("UPDATE balance_entries SET title = COALESCE(%s, title), body = COALESCE(%s, body) WHERE id = %s",
                    (title.strip() if title is not None else None, body.strip() + "\n" if body is not None else None, e["id"]))


def _branch(store: Store, task_id: str) -> str:
    """The task whose branch this one works on: its own, or for a review's fix the task that was reviewed."""
    t = tasks.get(store, task_id)
    while t["origin"] == "review" and t["parent_id"]: t = tasks.get(store, t["parent_id"])
    return t["id"]


def _went_in(sql_tasks: str) -> str:
    """The review fixes, of the tasks sql_tasks selects, not left out of a merge and not under way: one closed as not
    done, or as not known to be done, has nothing in the game for its entries to describe, and one still being worked
    has not finished its work."""
    from board import landing
    return ("SELECT id FROM tasks WHERE origin = 'review' AND parent_id IN (%s) AND status IN ('review', 'closed') AND NOT (status = 'closed' AND "
            "(COALESCE(outcome, '') LIKE '%s%%%%' OR COALESCE(outcome, '') LIKE '%s%%%%'))" % (sql_tasks, landing.NOT_DONE, landing.UNKNOWN))


def fixes_in(cur, repo: str, t: dict, head: str | None) -> list[str]:
    """The review fixes on t's branch whose work is in head, the commit of t's branch a batch merges or a merge took:
    the commit each pushed (or its branch stood at when it ended) is that commit or under it. A fix whose commit can't
    be told is not in it. The batch and the landing both ask this, so the file a batch writes and the entry landing
    publishes are the same."""
    from board import landing, workspace
    cur.execute(_went_in("%s"), (t["id"],))
    return [f["id"] for f in cur.fetchall()
            if workspace.in_merge(repo, landing._pushed(cur, f["id"]) or landing._ran_to(cur, repo, t["branch"], f["id"]), head)]


def landed(cur, task_id: str, fixes: list[str]) -> None:
    """Inside a landing's change, once its fixes are closed: the entries of a task whose pull request merged, and of
    the review fixes whose work the merge took (fixes_in), are published."""
    ids = [task_id] + list(fixes)
    cur.execute("UPDATE balance_entries SET published_at = %%s WHERE published_at IS NULL AND task_id IN (%s)" % ", ".join(["%s"] * len(ids)), (now(), *ids))


def closed_alone(cur, task_id: str) -> None:
    """Inside the change that closes a task with nothing to merge: its entries are published. A review fix's wait for
    the landing of the branch it fixes, and a task with a pull request for its merge."""
    cur.execute("SELECT origin, pull_request, status FROM tasks WHERE id = %s", (task_id,))
    t = cur.fetchone()
    if t and t["status"] == "closed" and t["origin"] != "review" and t["pull_request"] is None:
        cur.execute("UPDATE balance_entries SET published_at = %s WHERE published_at IS NULL AND task_id = %s", (now(), task_id))


def entries(store: Store, extra: list[str] | None = None) -> list[dict]:
    """The entries the game's main is to hold: those published (George's own, and those of work that reached main), and
    those of the tasks in extra (a batch's own, with their fixes). Newest first."""
    extra = list(extra or [])
    rows = store.all("SELECT * FROM balance_entries ORDER BY entry_date DESC, created_at DESC, code")
    return [e for e in rows if e["published_at"] or e["task_id"] in extra]


def begun(store: Store) -> bool:
    """Whether the board writes the game's Docs/BalanceLog/: once George has imported the game's own entries, or begun
    the log empty where the game has none."""
    return bool(store.one("SELECT 1 AS x FROM events WHERE kind IN ('balance.import', 'balance.begin') LIMIT 1"))


def begin(store: Store, game: str) -> None:
    """Begin the log empty, for a game whose main (the checkout game) holds no entry of its own to import."""
    folder = os.path.join(game, FOLDER)
    there = sorted(f for f in os.listdir(folder) if f.startswith("BL-") and f.endswith(".md")) if os.path.isdir(folder) else []
    if there: raise Refused("the game's %s holds %d entries (%s, ...): import them with board balance import --folder %s" % (FOLDER, len(there), there[0], folder))
    if begun(store): raise Refused("the board writes the balance log already")
    with store.change("balance.begin", folder=folder): pass


def name(e: dict) -> str:
    return "%s-%s.md" % (e["code"], e["slug"])


def day(d: datetime.date) -> str:
    return "%d %s" % (d.day, d.strftime("%b %Y"))


def text(e: dict) -> str:
    return "# %s: %s (%s)\n\n%s" % (e["code"], e["title"], day(e["entry_date"]), e["body"].rstrip("\n") + "\n")


def files(store: Store, extra: list[str] | None = None) -> dict[str, str] | None:
    """Every file of Docs/BalanceLog/: one per entry and an index. None until the log is begun (begun), so a store not
    yet given the folder's own entries never empties it."""
    if not begun(store): return None
    es = entries(store, extra)
    out = {FOLDER + name(e): text(e) for e in es}
    index = [HEADER, "", "# The balance log", "",
             "One entry for each change to a balance number or to a maths page (`Docs/CombatMaths.md`, `Docs/ItemMaths.md`, "
             "`Docs/SkillMaths.md`), a records-only change included. Each is named for the task that made it, and cited by its "
             "code (`BL-<task>`). Entries BL-001 to BL-061 are the closed `Docs/BalanceLog.md`. Newest first:", ""]
    index += ["- [%s](%s) %s: %s" % (e["code"], name(e), day(e["entry_date"]), e["title"]) for e in es]
    out[FOLDER + "README.md"] = "\n".join(index) + "\n"
    return out


def blob(data: str | bytes) -> str:
    """The git blob id of a file's text, as git hash-object gives it."""
    data = data.encode("utf-8") if isinstance(data, str) else data
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def _blobs(repo: str, commit: str) -> dict[str, str]:
    from board import workspace
    out = {}
    for line in workspace.git(repo, "ls-tree", commit, "--", FOLDER).splitlines():
        meta, _, path = line.partition("\t")
        if meta.split()[1:2] == ["blob"]: out[path] = meta.split()[2]
    return out


def diverged(store: Store, repo: str, commit: str) -> list[str]:
    """The entry files a commit of the game's main holds otherwise than the board last wrote them there or brought them
    in (on_main), and otherwise than their entries read now: changed or deleted by a pull request merged by hand. A
    batch writing the folder would write over them. None until the log is begun."""
    if not begun(store): return []
    there = _blobs(repo, commit); out = []
    for e in store.all("SELECT * FROM balance_entries"):
        b = there.get(FOLDER + name(e))
        if (b is None and not e["on_main"]) or b in (e["on_main"], blob(text(e))): continue
        out.append(name(e))
    return sorted(out)


def wrote(store: Store, repo: str, commit: str, current_only: bool = False) -> None:
    """Remember, for each entry whose file a commit of main holds, that main holds it so: after a batch the board built
    lands, every one; otherwise only those that read as their entries do now (current_only), which the board wrote."""
    if not begun(store): return
    there = _blobs(repo, commit); seen = []
    for e in store.all("SELECT id, code, slug, title, entry_date, body, on_main FROM balance_entries"):
        b = there.get(FOLDER + name(e))
        if b and b != e["on_main"] and (not current_only or b == blob(text(e))): seen.append((b, e["id"]))
    if seen:
        with store.change("balance.on_main", commit=commit[:12], entries=len(seen)) as (cur, d):
            for b, eid in seen: cur.execute("UPDATE balance_entries SET on_main = %s WHERE id = %s", (b, eid))


def load_folder(store: Store, folder: str, take: tuple[str, ...] = (), overwrite: tuple[str, ...] = ()) -> list[str]:
    """Bring the entries the game's Docs/BalanceLog/ holds as files into the store, in one change, each as it is
    written: its code, title, date and body. A file the store holds already, by its code and slug, is passed over when
    it reads as the board last wrote or brought it in, or as its entry does now; one changed since on main alone is a
    correction, and its entry takes it. Where the entry was rewritten on the board too, George says which stands: take
    for main's file, overwrite for the board's entry, which the next batch writes over main's (and writes back, where
    main deleted it). One whose code the store holds under another slug is refused. Returns the codes brought in or
    corrected."""
    found = {}
    for fn in sorted(os.listdir(folder)):
        if not (fn.startswith("BL-") and fn.endswith(".md")): continue
        with open(os.path.join(folder, fn), "rb") as f: raw = f.read()
        head, _, body = raw.decode("utf-8").partition("\n\n")
        m = HEADING.match(head.strip())
        if not m or not fn.startswith(m.group(1) + "-"): raise Refused("%s does not start with a heading # BL-<code>: <title> (<date>) that its name begins with" % fn)
        found[m.group(1)] = (_slug(fn[len(m.group(1)) + 1:-3]), m.group(2), datetime.datetime.strptime(m.group(3), "%d %b %Y").date(), body, blob(raw))
    if not found and not overwrite: raise Refused("%s holds no BL-*.md entry" % folder)
    held = {e["code"]: e for e in store.all("SELECT * FROM balance_entries")}
    for code in take + overwrite:
        if code not in held: raise Refused("there is no balance log entry %s" % code)
    both = set(take) & set(overwrite)
    if both: raise Refused("%s can't both take main's file and overwrite it" % ", ".join(sorted(both)))
    for code in take:
        if code not in found: raise Refused("%s holds no file of %s to take" % (folder, code))
    new, corrected, kept, unsure = [], [], [], []
    for code, (slug, title, on, body, b) in found.items():
        e = held.get(code)
        if not e: new.append(code); continue
        if name(e) != "%s-%s.md" % (code, slug): raise Refused("%s is in the store already, as %s" % (code, name(e)))
        if code in overwrite: kept.append((code, b)); continue
        if b in (e["on_main"], blob(text(e))): continue                  # the board's own file, or one imported before
        if code in take or (e["on_main"] and blob(text(e)) == e["on_main"]): corrected.append(code)
        else: unsure.append(code)
    kept += [(c, None) for c in overwrite if c not in found]           # deleted on main: the next batch writes it back
    if unsure:
        raise Refused("%s changed on the game's main and on the board both since the board last wrote %s. Say which stands: "
                      "--take <code> for main's file, or --overwrite <code> for the board's entry, which the next batch writes over main's"
                      % (", ".join(unsure), "them" if len(unsure) > 1 else "it"))
    if not (new or corrected or kept): raise Refused("every entry of %s is in the store already" % folder)
    with store.change("balance.import", folder=folder, entries=len(new), corrected=corrected, overwrite=[c for c, _ in kept]) as (cur, d):
        for code in new:
            slug, title, on, body, b = found[code]
            _unique(cur, code, slug)
            eid = store.new_id(cur, "b", "balance_entries")
            cur.execute("INSERT INTO balance_entries (id, code, slug, title, entry_date, body, task_id, created_at, published_at, on_main) "
                        "VALUES (%s, %s, %s, %s, %s, %s, NULL, %s, %s, %s)", (eid, code, slug, title, on, body.strip() + "\n", now(), now(), b))
        for code in corrected:
            slug, title, on, body, b = found[code]
            cur.execute("UPDATE balance_entries SET title = %s, entry_date = %s, body = %s, on_main = %s WHERE code = %s", (title, on, body.strip() + "\n", b, code))
        for code, b in kept:
            cur.execute("UPDATE balance_entries SET on_main = %s WHERE code = %s", (b, code))
    return new + corrected + [c for c, _ in kept]
