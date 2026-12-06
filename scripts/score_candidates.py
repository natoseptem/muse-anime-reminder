#!/usr/bin/env python3
"""Rank AniList season candidates against the user's 15-question answers.

Usage:
    python3 score_candidates.py --candidates candidates.json --answers answers.json --top 10
    python3 score_candidates.py --candidates candidates.json --answers answers.json --format json

answers.json maps question ids (see references/preference-questions.md) to
"yes", "no" or "neutral". Missing ids count as "neutral".
Scoring: yes adds +2 per matching AniList genre and +1 per matching tag,
no subtracts the same, neutral adds nothing. Popularity is only a small
tiebreaker. The reasons printed for each pick name the matched genres and
tags, so the agent can explain every recommendation in plain words.
"""

import argparse
import json
import math
import sys

# question id -> (genres, tags) in AniList vocabulary
# v2 (2026-12-06): genre questions were consolidated (SF+fantasy merged,
# sports+music merged) to make room for story, emotion, character and
# production questions. Dropped v1 ids (q05_scifi, q06_fantasy, q07_mystery,
# q09_sports, q10_music, q11_drama) in an old answers file are ignored.
MAPPING = {
    "q01_action": (["Action"], ["Battle Royale", "Martial Arts", "Swordplay", "War"]),
    "q16_otherworld": (["Sci-Fi", "Fantasy", "Mecha"], ["Isekai", "Space", "Magic", "Time Travel", "Cyberpunk", "Dragons"]),
    "q02_romance": (["Romance"], ["Love Triangle", "Marriage", "Unrequited Love"]),
    "q03_slice_of_life": (["Slice of Life"], ["Iyashikei", "Cute Girls Doing Cute Things", "Family Life"]),
    "q04_comedy": (["Comedy"], ["Parody", "Slapstick", "Satire"]),
    "q17_dedication": (["Sports", "Music"], ["Band", "Idol", "Baseball", "Football", "Boxing", "Dancing"]),
    "q18_plot": (["Mystery", "Thriller"], ["Detective", "Conspiracy", "Amnesia"]),
    "q19_emotional": (["Drama"], ["Tragedy", "Coming of Age", "Family Life", "Death"]),
    "q12_dark": (["Psychological"], ["War", "Gore", "Survival", "Tragedy", "Dystopian", "Death"]),
    "q08_horror": (["Horror"], ["Gore", "Ghost", "Monster Girl", "Survival", "Zombies", "Vampire"]),
    "q20_character": ([], ["Coming of Age", "Found Family", "Family Life"]),
    "q13_moe_cast": ([], ["Cute Girls Doing Cute Things", "Female Protagonist", "Maid", "School Girl"]),
    # q21_production, q14_original and q15_short_series are structural,
    # handled separately below.
    "q21_production": ([], []),
    "q14_original": ([], []),
    "q15_short_series": ([], []),
}

SIGN = {"yes": 1, "no": -1, "neutral": 0}


def score_one(cand, answers):
    score, reasons = 0.0, []
    genres = set(cand.get("genres") or [])
    tags = set(cand.get("tags") or [])
    for qid, (gs, ts) in MAPPING.items():
        sign = SIGN.get(str(answers.get(qid, "neutral")).lower(), 0)
        if sign == 0:
            continue
        hit_g = [g for g in gs if g in genres]
        hit_t = [t for t in ts if t in tags]
        delta = sign * (2 * len(hit_g) + 1 * len(hit_t))
        if delta:
            score += delta
            verb = "matches" if sign > 0 else "clashes with"
            reasons.append(f"{verb} {qid}: {', '.join(hit_g + hit_t)}")
    # Structural preferences.
    sign14 = SIGN.get(str(answers.get("q14_original", "neutral")).lower(), 0)
    if sign14:
        if cand.get("source") == "ORIGINAL":
            score += 2 * sign14
            reasons.append("matches q14_original: original work" if sign14 > 0
                           else "clashes with q14_original: original work")
        if cand.get("is_sequel"):
            score -= 2 * sign14
            reasons.append("sequel" if sign14 > 0 else "sequel (preferred)")
    sign15 = SIGN.get(str(answers.get("q15_short_series", "neutral")).lower(), 0)
    eps = cand.get("episodes")
    if sign15 and eps:
        if eps <= 14:
            score += 1.5 * sign15
            reasons.append(f"{eps} episodes (one cour)")
        elif eps >= 24:
            score -= 1.5 * sign15
            reasons.append(f"{eps} episodes (long run)")
    pop = cand.get("popularity") or 0
    score += min(math.log10(pop + 1) / 5.0, 1.0)  # small tiebreaker only
    # Production quality: no genre or tag captures it, so a yes leans on the
    # community score when one exists (pre-season it is often null, and then
    # this question simply has no effect yet). A no disables that lean.
    sign21 = SIGN.get(str(answers.get("q21_production", "neutral")).lower(), 0)
    avg = cand.get("average_score")
    if sign21 > 0 and avg:
        bonus = max(min((avg - 60) / 20.0, 1.5), -1.5)
        if bonus:
            score += bonus
            reasons.append(f"average score {avg} (production quality matters to this user)")
    return score, reasons


def rank(cands, answers, top=10):
    scored = []
    for c in cands:
        s, r = score_one(c, answers)
        scored.append({**c, "score": round(s, 2), "reasons": r})
    scored.sort(key=lambda c: (-c["score"], -(c.get("popularity") or 0)))
    return scored[:top]


def to_markdown(ranked):
    lines = []
    for i, c in enumerate(ranked, 1):
        name = c.get("title_native") or c.get("title_romaji") or "?"
        lines.append(f"{i}. {name} ({c.get('title_romaji') or ''}) - score {c['score']}"
                     f" - starts {c.get('start_date') or 'TBA'}"
                     f" - genres: {', '.join(c.get('genres') or [])}")
        for r in c["reasons"]:
            lines.append(f"   - {r}")
        if c.get("site_url"):
            lines.append(f"   - {c['site_url']}")
    return "\n".join(lines) + ("\n" if lines else "")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--candidates", required=True)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = ap.parse_args(argv)
    with open(args.candidates, encoding="utf-8") as f:
        cands = json.load(f)
    with open(args.answers, encoding="utf-8") as f:
        answers = json.load(f)
    ranked = rank(cands, answers, args.top)
    print(json.dumps(ranked, ensure_ascii=False, indent=2) if args.format == "json"
          else to_markdown(ranked), end="" if args.format == "markdown" else "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
