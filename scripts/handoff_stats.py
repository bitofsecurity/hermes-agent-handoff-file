#!/usr/bin/env python3
"""Measure what Hermes Agent handoffs save, from the agent's own logs.

Reads (read-only):
  ~/.hermes/logs/agent.log*   one "API call #N" line per model call
  ~/.hermes/state.db          session messages, used to find handoffs

Prints context read per call by position in the session, and the
last-N-before vs first-N-after comparison for every handoff found.
"""
import argparse, glob, os, re, sqlite3, statistics as st, time
from collections import defaultdict

LINE = re.compile(
    r"^(\S+ \S+),\d+ INFO \[([^\]]+)\] agent\.conversation_loop: API call #\d+: "
    r"model=(\S+) provider=\S+ in=(\d+) out=(\d+) total=\d+ latency=\S+"
    r"(?: cache=(\d+)/\d+ \(\d+%\))?(?: write=(\d+))?")
PROMPT_START = re.compile(r"\b(Resume|Continue)\b")


def weighted(c):
    uncached = max(c["inp"] - c["cr"] - c["cw"], 0)
    return uncached + 5 * c["out"] + 0.1 * c["cr"] + 1.25 * c["cw"]


def load_calls(log_glob, model):
    calls = defaultdict(list)
    for path in sorted(glob.glob(log_glob)):
        with open(path, errors="ignore") as fh:
            for line in fh:
                if "API call #" not in line:
                    continue
                m = LINE.match(line)
                if not m or model not in m.group(3):
                    continue
                ts, sid, _, inp, out, cr, cw = m.groups()
                calls[sid].append(dict(ts=ts, inp=int(inp), out=int(out),
                                       cr=int(cr or 0), cw=int(cw or 0)))
    for v in calls.values():
        v.sort(key=lambda c: c["ts"])
    return calls


def find_handoffs(db_path, since):
    """Pairs (old_session, new_session): the new session's first user message
    is a resume prompt that an earlier session's assistant message contained."""
    db = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    q = lambda s, a=(): db.execute(s, a).fetchall()
    firsts = q("""SELECT m.session_id, m.timestamp, m.content FROM messages m
                  WHERE m.role='user' AND m.timestamp > ? AND m.id =
                  (SELECT min(id) FROM messages WHERE session_id=m.session_id AND role='user')""",
               (since,))
    pairs = []
    for sid, ts, text in firsts:
        m = PROMPT_START.search(text or "")
        if not m:
            continue
        key = text[m.start():m.start() + 45]
        row = q("""SELECT session_id FROM messages WHERE role='assistant'
                   AND timestamp < ? AND timestamp > ? AND session_id != ?
                   AND content LIKE ? ORDER BY timestamp DESC LIMIT 1""",
                (ts, ts - 2 * 86400, sid, "%" + key + "%"))
        if row:
            pairs.append((row[0][0], sid))
    return pairs


def mean(xs):
    return st.mean(xs) if xs else 0.0


def main():
    home = os.path.expanduser("~/.hermes")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--logs", default=f"{home}/logs/agent.log*")
    ap.add_argument("--db", default=f"{home}/state.db")
    ap.add_argument("--model", default="claude-opus", help="model name substring")
    ap.add_argument("--window", type=int, default=20, help="calls each side of a handoff")
    ap.add_argument("--days", type=int, default=30, help="look-back for handoffs")
    a = ap.parse_args()

    calls = load_calls(a.logs, a.model)
    allc = [c for v in calls.values() for c in v]
    if not allc:
        raise SystemExit(f"no '{a.model}' calls found in {a.logs}")
    print(f"{len(allc)} {a.model} calls, {allc and min(c['ts'] for c in allc)} to "
          f"{max(c['ts'] for c in allc)}")
    print(f"mean context per call {mean([c['inp'] for c in allc])/1e3:.1f}K, "
          f"weighted {mean([weighted(c) for c in allc])/1e3:.1f}K\n")

    long_s = [v for v in calls.values() if len(v) >= 100]
    print(f"Context per call by position ({len(long_s)} sessions with 100+ calls)")
    for lo in range(0, 160, 20):
        cs = [c for v in long_s for c in v[lo:lo + 20]]
        if cs:
            n = sum(1 for v in long_s if len(v) > lo)
            print(f"  calls {lo+1:3d}-{lo+20:3d}  sessions {n:3d}  context {mean([c['inp'] for c in cs])/1e3:6.1f}K"
                  f"  weighted {mean([weighted(c) for c in cs])/1e3:5.1f}K")

    N = a.window
    rows = []
    for old, new in find_handoffs(a.db, time.time() - a.days * 86400):
        after = calls.get(new, [])
        if len(after) < N:
            continue
        before = [c for c in calls.get(old, []) if c["ts"] < after[0]["ts"]]
        if len(before) < N:
            continue
        b, f = before[-N:], after[:N]
        rows.append((mean([c["inp"] for c in b]), mean([c["inp"] for c in f]),
                     mean([weighted(c) for c in b]), mean([weighted(c) for c in f])))
    print(f"\nHandoffs with {N}+ calls each side: {len(rows)}")
    if rows:
        cb, ca, wb, wa = (mean([r[i] for r in rows]) for i in range(4))
        print(f"  context per call  {cb/1e3:6.1f}K -> {ca/1e3:6.1f}K  (down {100*(1-ca/cb):.0f}%)")
        print(f"  weighted per call {wb/1e3:6.1f}K -> {wa/1e3:6.1f}K  (down {100*(1-wa/wb):.0f}%)")
        print(f"  cheaper after the handoff: {sum(r[3] < r[2] for r in rows)} of {len(rows)}")


if __name__ == "__main__":
    main()
