#!/usr/bin/env python3
"""Collect a year of Claude usage into one stats.json. Local only, no network.

  collect.py --out stats.json [--year 2026] [--export claude-export.zip]
             [--claude-dir ~/.claude]

Every block in the output carries a "covers" date range, because the sources do
not all reach back the same distance. Slides must say what a number counts.
"""
import argparse
import json
import os
import re
import subprocess
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta

from sources import read_export, read_history, read_sessions, read_stats_cache

STOP = set("""a an the and or but if then so to of in on at for with from by as is are was were be
been it its this that these those i me my we our you your he she they them their do does did not
no yes can could should would will just have has had what which who how why when where there here
into out up down over about also than too very s t re ll ve m d im dont lets let us one any all
some more need want make now use get like please ok okay""".split())
CORRECTION = re.compile(r"^(no|nope|stop|wait|actually|don'?t|not that|wrong|undo|revert)\b", re.I)
POLITE = re.compile(r"\b(please|thanks|thank you|thx)\b", re.I)
PASTE = re.compile(r"\[Pasted text #\d+[^\]]*\]")
IMAGE = re.compile(r"\[Image #\d+[^\]]*\]")


def clean(text):
    """Drop paste and image placeholders and file paths so they don't count as words."""
    text = IMAGE.sub(" ", PASTE.sub(" ", text))
    return re.sub(r"\S*/\S+", " ", text).strip()


def streak(days):
    best, cur, best_end, prev = 0, 0, None, None
    for d in sorted(days):
        cur = cur + 1 if prev and d - prev == timedelta(days=1) else 1
        if cur > best:
            best, best_end = cur, d
        prev = d
    if not best:
        return {"days": 0}
    return {"days": best, "from": str(best_end - timedelta(days=best - 1)), "to": str(best_end)}


def phrases(texts, n, top):
    c = Counter()
    for t in texts:
        if t.startswith("/") or len(t) > 600:
            continue
        words = re.findall(r"[a-z']+", t.lower())
        for i in range(len(words) - n + 1):
            gram = words[i:i + n]
            if sum(1 for w in gram if w in STOP or len(w) < 3) > (n - 1) // 2:
                continue
            c[" ".join(gram)] += 1
    return [{"text": k, "count": v} for k, v in c.most_common(top) if v >= 3]


def git_commits(path, year):
    if not os.path.isdir(os.path.join(path, ".git")):
        return None
    try:
        email = subprocess.run(["git", "-C", path, "config", "user.email"],
                               capture_output=True, text=True, timeout=10).stdout.strip()
        cmd = ["git", "-C", path, "rev-list", "--count", "--all",
               "--since=%d-01-01" % year, "--until=%d-12-31 23:59:59" % year]
        if email:
            cmd.append("--author=" + email)
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout.strip()
        return int(out)
    except Exception:
        return None


def time_shape(times):
    by_month, by_hour, by_wd = [0] * 12, [0] * 24, [0] * 7
    per_day = Counter()
    for dt in times:
        by_month[dt.month - 1] += 1
        by_hour[dt.hour] += 1
        by_wd[dt.weekday()] += 1
        per_day[dt.date()] += 1
    n = max(1, len(times))
    busiest = per_day.most_common(1)
    return {
        "by_month": by_month, "by_hour": by_hour, "by_weekday_mon_first": by_wd,
        "active_days": len(per_day),
        "longest_streak": streak(per_day.keys()),
        "busiest_day": {"date": str(busiest[0][0]), "count": busiest[0][1]} if busiest else None,
        "night_share": round(sum(by_hour[22:] + by_hour[:5]) / n, 3),
        "early_share": round(sum(by_hour[5:9]) / n, 3),
        "weekend_share": round((by_wd[5] + by_wd[6]) / n, 3),
        "peak_hour": by_hour.index(max(by_hour)) if times else None,
    }


def text_shape(typed):
    """How the person writes: length, questions, manners, favourite words."""
    words = [len(t.split()) for t in typed]
    n = max(1, len(typed))
    return {
        "avg_words_per_prompt": round(sum(words) / float(n), 1),
        "longest_prompt_words": max(words or [0]),
        "one_word_share": round(sum(1 for w in words if w <= 2) / float(n), 3),
        "question_share": round(sum(1 for t in typed if t.rstrip().endswith("?")) / float(n), 3),
        "corrections": sum(1 for t in typed if CORRECTION.search(t)),
        "polite_prompts": sum(1 for t in typed if POLITE.search(t)),
        "top_words": [{"text": k, "count": v} for k, v in Counter(
            w for t in typed if len(t) <= 600 for w in re.findall(r"[a-z']+", t.lower())
            if w not in STOP and len(w) > 3).most_common(25)],
        "top_phrases": phrases(typed, 2, 15) + phrases(typed, 3, 10),
    }


def code_block(rows, year):
    texts = [r["text"] for r in rows]
    pastes = sum(len(PASTE.findall(t)) for t in texts)
    images = sum(len(IMAGE.findall(t)) for t in texts)
    typed = [c for c in (clean(t) for t in texts if t and not t.startswith("/")) if c]
    words = [len(t.split()) for t in typed]
    slash = Counter(t.split()[0] for t in texts if t.startswith("/") and len(t) > 1)
    proj = defaultdict(lambda: {"prompts": 0, "days": set(), "first": None, "last": None})
    for r in rows:
        p = proj[r["project"]]
        p["prompts"] += 1
        p["days"].add(r["dt"].date())
        p["first"] = p["first"] or str(r["dt"].date())
        p["last"] = str(r["dt"].date())
    projects = []
    for path, p in sorted(proj.items(), key=lambda kv: -kv[1]["prompts"])[:12]:
        projects.append({"path": path, "name": os.path.basename(path.rstrip("/")) or path,
                         "prompts": p["prompts"], "active_days": len(p["days"]),
                         "first": p["first"], "last": p["last"],
                         "my_commits_this_year": git_commits(path, year) if path else None})
    out = {
        "covers": {"from": str(rows[0]["dt"].date()), "to": str(rows[-1]["dt"].date())},
        "prompts": len(rows),
        "sessions": len(set(r["session"] for r in rows if r["session"])),
        "first_prompt": {"date": str(rows[0]["dt"].date()), "text": rows[0]["text"][:140]},
        "images_pasted": images,
        "text_pastes": pastes,
        "slash_commands": dict(slash.most_common(10)),
        "projects": projects,
    }
    out.update(text_shape(typed))
    out.update(time_shape([r["dt"] for r in rows]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--year", type=int, default=date.today().year)
    ap.add_argument("--export", help="claude.ai data export: zip, folder or conversations.json")
    ap.add_argument("--claude-dir", default=os.path.expanduser("~/.claude"))
    args = ap.parse_args()

    stats = {"year": args.year, "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
             "sources": [], "notes": []}
    all_times = []

    rows = read_history(args.claude_dir, args.year)
    if rows:
        stats["claude_code"] = code_block(rows, args.year)
        stats["sources"].append("Claude Code prompt history")
        all_times += [r["dt"] for r in rows]

    sess = read_sessions(args.claude_dir, args.year)
    if sess:
        stats["claude_code_sessions"] = sess
        stats["sources"].append("Claude Code session files")
        stats["notes"].append(
            "Session files only exist from %s. Tools, models, tokens, hours and files edited "
            "count from that date, not the whole year. Say so on any slide that uses them."
            % sess["covers"]["from"])

    cache = read_stats_cache(args.claude_dir, args.year)
    if cache:
        stats["claude_code_earlier_totals"] = cache
        stats["sources"].append("Claude Code saved daily totals")
        if sess and cache.get("covers", {}).get("to"):
            stats["notes"].append(
                "Saved daily totals run %s to %s. Between that and %s there is no token or tool "
                "data, so yearly token and tool totals are 'at least' numbers."
                % (cache["covers"]["from"], cache["covers"]["to"], sess["covers"]["from"]))

    if args.export:
        ex = read_export(args.export, args.year)
        times = ex.pop("times")
        ex.update(text_shape([c for c in (clean(t) for t in ex.pop("texts")) if c]))
        ex.update(time_shape(times))
        stats["claude_ai"] = ex
        stats["sources"].append("claude.ai export")
        stats["notes"].append(
            "The claude.ai export has no tool, model or token data. Its 'titles' are the "
            "person's chat titles: group them into themes yourself, and show the person the "
            "themes before any go on a slide.")
        all_times += times

    if not all_times:
        raise SystemExit("No Claude activity found for %d in %s%s." % (
            args.year, args.claude_dir, " or the export" if args.export else ""))

    combined = time_shape(all_times)
    combined["prompts"] = len(all_times)
    combined["covers"] = {"from": str(min(all_times).date()), "to": str(max(all_times).date())}
    stats["combined"] = combined

    with open(args.out, "w") as f:
        json.dump(stats, f, indent=2, default=str)
    c = combined
    print("Wrote %s" % args.out)
    print("Sources: %s" % ", ".join(stats["sources"]))
    print("%d prompts on %d days, %s to %s; longest streak %d days" % (
        c["prompts"], c["active_days"], c["covers"]["from"], c["covers"]["to"],
        c["longest_streak"]["days"]))
    for n in stats["notes"]:
        print("NOTE: " + n)


if __name__ == "__main__":
    main()
