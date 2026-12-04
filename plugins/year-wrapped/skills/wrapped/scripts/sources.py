"""Readers for the places Claude usage is stored. Everything is read locally;
nothing here makes a network call.

  read_history      ~/.claude/history.jsonl   every prompt typed in Claude Code
  read_sessions     ~/.claude/projects/**.jsonl  full sessions (kept ~30 days by default)
  read_stats_cache  ~/.claude/stats-cache.json   daily totals Claude Code saved earlier
  read_export       a claude.ai data export (zip or folder with conversations.json)
"""
import glob
import json
import os
import re
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone

IDLE_GAP = 300  # seconds; a longer pause does not count as active time


def _local(ts):
    """ISO string or epoch ms -> naive local datetime, or None."""
    try:
        if isinstance(ts, (int, float)):
            return datetime.fromtimestamp(ts / 1000.0)
        dt = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone().replace(tzinfo=None)
    except Exception:
        return None


def _jsonl(path):
    try:
        with open(path, errors="replace") as f:
            for line in f:
                try:
                    yield json.loads(line)
                except Exception:
                    continue
    except OSError:
        return


def read_history(claude_dir, year):
    """-> list of {dt, text, project, session} for the year, oldest first."""
    rows = []
    for j in _jsonl(os.path.join(claude_dir, "history.jsonl")):
        dt = _local(j.get("timestamp"))
        if not dt or dt.year != year:
            continue
        rows.append({"dt": dt, "text": (j.get("display") or "").strip(),
                     "project": j.get("project") or "", "session": j.get("sessionId") or ""})
    rows.sort(key=lambda r: r["dt"])
    return rows


def read_sessions(claude_dir, year):
    """Aggregate the session files that still exist. Returns None if there are none."""
    files = glob.glob(os.path.join(claude_dir, "projects", "**", "*.jsonl"), recursive=True)
    usage = {}                      # message id -> (model, usage dict)
    tool_ids = set()
    tools, skills, models = Counter(), Counter(), Counter()
    files_touched = set()
    thinking_ms = 0
    subagents = 0
    stamps = defaultdict(list)      # session id -> [datetime]
    first = last = None
    for path in files:
        for j in _jsonl(path):
            dt = _local(j.get("timestamp"))
            if not dt or dt.year != year:
                continue
            first = dt if first is None or dt < first else first
            last = dt if last is None or dt > last else last
            kind = j.get("type")
            if kind in ("user", "assistant") and not j.get("isSidechain"):
                stamps[j.get("sessionId") or path].append(dt)
            if kind != "assistant":
                continue
            msg = j.get("message") or {}
            if not isinstance(msg, dict):
                continue
            thinking_ms += j.get("thinkingDurationMs") or 0
            mid = msg.get("id") or j.get("uuid")
            model = msg.get("model") or ""
            if msg.get("usage") and model and not model.startswith("<"):
                usage[mid] = (model, msg["usage"])
            for blk in msg.get("content") or []:
                if not isinstance(blk, dict) or blk.get("type") != "tool_use":
                    continue
                if blk.get("id") in tool_ids:
                    continue
                tool_ids.add(blk.get("id"))
                name = blk.get("name") or "?"
                inp = blk.get("input") or {}
                tools[name] += 1
                if name == "Skill" and inp.get("skill"):
                    skills[inp["skill"]] += 1
                if name in ("Agent", "Task"):
                    subagents += 1
                if name in ("Edit", "Write", "NotebookEdit", "MultiEdit") and inp.get("file_path"):
                    files_touched.add(inp["file_path"])
    if first is None:
        return None
    tok = Counter()
    for model, u in usage.values():
        models[model] += 1
        tok["input"] += u.get("input_tokens") or 0
        tok["output"] += u.get("output_tokens") or 0
        tok["cache_read"] += u.get("cache_read_input_tokens") or 0
        tok["cache_write"] += u.get("cache_creation_input_tokens") or 0
        stu = u.get("server_tool_use") or {}
        tok["web_searches"] += stu.get("web_search_requests") or 0
    active, longest = 0.0, (0.0, None)
    for sid, ts in stamps.items():
        ts.sort()
        secs = sum((b - a).total_seconds() for a, b in zip(ts, ts[1:])
                   if 0 < (b - a).total_seconds() <= IDLE_GAP)
        active += secs
        if secs > longest[0]:
            longest = (secs, ts[0].strftime("%Y-%m-%d"))
    mcp = Counter()
    for name, n in tools.items():
        if re.match(r"^mcp__[A-Za-z0-9_-]+__[A-Za-z0-9_-]+$", name):
            mcp[name.split("__")[1]] += n
    return {
        "covers": {"from": first.strftime("%Y-%m-%d"), "to": last.strftime("%Y-%m-%d")},
        "sessions": len(stamps),
        "assistant_turns": len(usage),
        "models": dict(models.most_common()),
        "tokens": dict(tok),
        "tool_calls": sum(tools.values()),
        "tools": dict(tools.most_common(15)),
        "connectors": dict(mcp.most_common(8)),
        "skills": dict(skills.most_common(10)),
        "subagents_started": subagents,
        "files_edited": len(files_touched),
        "thinking_hours": round(thinking_ms / 3.6e6, 1),
        "active_hours": round(active / 3600.0, 1),
        "longest_session": {"active_hours": round(longest[0] / 3600.0, 1), "date": longest[1]},
    }


def read_stats_cache(claude_dir, year):
    """Daily totals Claude Code computed earlier. They may stop months ago."""
    path = os.path.join(claude_dir, "stats-cache.json")
    try:
        with open(path) as f:
            d = json.load(f)
    except Exception:
        return None
    y = str(year)
    days = [x for x in d.get("dailyActivity", []) if str(x.get("date", "")).startswith(y)]
    tok_days = [x for x in d.get("dailyModelTokens", []) if str(x.get("date", "")).startswith(y)]
    by_model = Counter()
    for x in tok_days:
        for m, n in (x.get("tokensByModel") or {}).items():
            by_model[m] += n
    if not days and not tok_days:
        return None
    return {
        "covers": {"from": min([x["date"] for x in days + tok_days]),
                   "to": d.get("lastComputedDate")},
        "messages": sum(x.get("messageCount", 0) for x in days),
        "tool_calls": sum(x.get("toolCallCount", 0) for x in days),
        "tokens_in_out": sum(by_model.values()),
        "tokens_by_model": dict(by_model.most_common()),
    }


def _load_export_conversations(path):
    path = os.path.expanduser(path)
    if os.path.isdir(path):
        hits = glob.glob(os.path.join(path, "**", "conversations.json"), recursive=True)
        if not hits:
            raise SystemExit("No conversations.json inside %s" % path)
        with open(hits[0]) as f:
            return json.load(f)
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if n.endswith("conversations.json")]
            if not names:
                raise SystemExit("No conversations.json inside %s" % path)
            return json.loads(z.read(names[0]).decode("utf-8", "replace"))
    with open(path) as f:
        return json.load(f)


def _msg_text(m):
    if m.get("text"):
        return m["text"]
    parts = [b.get("text", "") for b in m.get("content") or []
             if isinstance(b, dict) and b.get("type") == "text"]
    return "\n".join(parts)


def read_export(path, year):
    """claude.ai export -> counts, human message times and texts, chat titles."""
    convs = _load_export_conversations(path)
    times, texts, titles, longest = [], [], [], (0, "")
    n_convs = files = 0
    first = None
    for c in convs if isinstance(convs, list) else []:
        mine = []
        for m in c.get("chat_messages") or []:
            if m.get("sender") != "human":
                continue
            dt = _local(m.get("created_at"))
            if not dt or dt.year != year:
                continue
            mine.append(dt)
            text = _msg_text(m).strip()
            texts.append(text)
            files += len(m.get("attachments") or []) + len(m.get("files") or [])
            if first is None or dt < first[0]:
                first = (dt, (c.get("name") or "").strip())
        if not mine:
            continue
        n_convs += 1
        times += mine
        name = (c.get("name") or "").strip()
        if name:
            titles.append({"title": name, "messages": len(mine),
                           "date": min(mine).strftime("%Y-%m-%d")})
        if len(mine) > longest[0]:
            longest = (len(mine), name)
    times.sort()
    titles.sort(key=lambda t: -t["messages"])
    return {
        "conversations": n_convs,
        "messages": len(times),
        "files_shared": files,
        "first_chat": {"date": first[0].strftime("%Y-%m-%d"), "title": first[1]} if first else None,
        "longest_conversation": {"messages": longest[0], "title": longest[1]},
        "titles": titles[:400],
        "times": times,
        "texts": texts,
        "covers": {"from": times[0].strftime("%Y-%m-%d"), "to": times[-1].strftime("%Y-%m-%d")}
        if times else None,
    }
