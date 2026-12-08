"""A session's output as lines a person can read. The runner keeps every session's raw stream; this prints it."""
from __future__ import annotations

import json, time


def lines(event: dict) -> list[str]:
    kind = event.get("type"); helper = "    " if event.get("parent_tool_use_id") else ""
    if kind == "system" and event.get("subtype") == "init":
        return ["== session %s, model %s" % (event.get("session_id"), event.get("model"))]
    if kind == "assistant":
        out = []
        for b in (event.get("message") or {}).get("content", []):
            if b.get("type") == "text" and b.get("text", "").strip(): out.append(helper + b["text"].strip())
            elif b.get("type") == "tool_use":
                i = b.get("input") or {}
                what = i.get("command") or i.get("file_path") or i.get("pattern") or i.get("description") or i.get("query") or i.get("url") or ""
                out.append("%s> %s: %s" % (helper, b.get("name"), str(what).replace("\n", " ")[:200]))
        return out
    if kind == "result":
        return ["== ended: %s, %s turns, $%.2f at list prices" % (event.get("subtype"), event.get("num_turns"), event.get("total_cost_usd") or 0)]
    return []


def show(path: str, follow: bool = False, alive=lambda: False, out=print) -> None:
    with open(path) as f:
        while True:
            line = f.readline()
            if not line:
                if not follow or not alive(): return
                time.sleep(0.5); continue
            try: event = json.loads(line)
            except ValueError: continue
            for text in lines(event) if isinstance(event, dict) else []: out(text)
