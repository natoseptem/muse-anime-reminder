#!/usr/bin/env python3
"""Suggest 15-question answers from AniList-matched viewing history.

Usage:
    python3 profile_from_history.py --history history.json
    python3 profile_from_history.py --history history.json --format json

history.json is a list of {"title", "genres", "tags", "signal"} objects,
where the genres and tags come from matching the title on AniList and signal
is one of rated_high, watchlist, completed, watching, history, dropped.
See references/history-import.md for how to collect it and for the consent
rules that govern this data.

Output is a *suggestion* per question, never a final answer: the agent shows
each suggestion inside the normal question pass and the user's own pick
always wins. q14_original and q15_short_series cannot be inferred from
history and are always suggested as neutral.
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score_candidates import MAPPING  # noqa: E402

SIGNAL_WEIGHT = {
    "rated_high": 3.0,
    "watchlist": 2.0,
    "completed": 2.0,
    "watching": 1.0,
    "history": 1.0,
    "dropped": -2.0,
}
THRESHOLD = 4.0
NOT_INFERABLE = {"q14_original", "q15_short_series"}


def suggest(history):
    totals = {qid: 0.0 for qid in MAPPING}
    used = {qid: [] for qid in MAPPING}
    for entry in history:
        w = SIGNAL_WEIGHT.get(entry.get("signal", "history"))
        if w is None:
            raise SystemExit(f"Unknown signal: {entry.get('signal')!r} (title: {entry.get('title')!r})")
        genres = set(entry.get("genres") or [])
        tags = set(entry.get("tags") or [])
        for qid, (gs, ts) in MAPPING.items():
            if qid in NOT_INFERABLE:
                continue
            hits = sum(1 for g in gs if g in genres) + sum(1 for t in ts if t in tags)
            if hits:
                totals[qid] += w * hits
                used[qid].append(entry.get("title"))
    out = {}
    for qid in MAPPING:
        if qid in NOT_INFERABLE:
            out[qid] = {"suggestion": "neutral", "score": 0.0,
                        "note": "cannot be inferred from history, ask directly", "titles": []}
        else:
            s = totals[qid]
            sug = "yes" if s >= THRESHOLD else "no" if s <= -THRESHOLD else "neutral"
            out[qid] = {"suggestion": sug, "score": round(s, 1), "titles": used[qid][:5]}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--history", required=True)
    ap.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = ap.parse_args(argv)
    with open(args.history, encoding="utf-8") as f:
        history = json.load(f)
    result = suggest(history)
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for qid, r in result.items():
            extra = f" (from: {', '.join(r['titles'])})" if r["titles"] else ""
            note = f" [{r['note']}]" if r.get("note") else ""
            print(f"- {qid}: suggest {r['suggestion']} (score {r['score']}){extra}{note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
