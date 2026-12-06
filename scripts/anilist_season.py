#!/usr/bin/env python3
"""Fetch one season's TV anime lineup from the AniList GraphQL API.

Stdlib only. No API key is needed for AniList's public read data.

Usage:
    python3 anilist_season.py --season WINTER --year 2027 --out candidates.json
    python3 anilist_season.py --season WINTER --year 2027 --format markdown
    python3 anilist_season.py --input saved_response.json   # offline, parse a saved API response

AniList seasons: WINTER (Jan-Mar), SPRING (Apr-Jun), SUMMER (Jul-Sep), FALL (Oct-Dec).
Rate limit: normally 90 requests/minute, currently degraded to 30/minute
(https://docs.anilist.co/guide/rate-limiting). This script fetches one page
per request with a delay, and honours Retry-After on a 429 once.

If the API returns 403, the caller's IP is being blocked by AniList's CDN.
Do not hammer it: stop, tell the user, and fall back to web search as the
skill describes.
"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.request

API_URL = "https://graphql.anilist.co"
USER_AGENT = "muse-anime-reminder/0.1 (personal anime season skill)"

QUERY = """
query ($season: MediaSeason, $year: Int, $page: Int, $perPage: Int) {
  Page(page: $page, perPage: $perPage) {
    pageInfo { hasNextPage currentPage lastPage }
    media(season: $season, seasonYear: $year, type: ANIME, format: TV,
          sort: POPULARITY_DESC, isAdult: false) {
      id
      title { romaji english native }
      format
      status
      season
      seasonYear
      startDate { year month day }
      endDate { year month day }
      episodes
      duration
      genres
      tags { name rank isMediaSpoiler }
      averageScore
      popularity
      description(asHtml: false)
      coverImage { large }
      siteUrl
      source
      relations { edges { relationType } }
      studios(isMain: true) { nodes { name } }
      nextAiringEpisode { airingAt episode timeUntilAiring }
    }
  }
}
"""


def fetch_page(season, year, page, per_page=50, timeout=30):
    body = json.dumps({
        "query": QUERY,
        "variables": {"season": season, "year": year, "page": page, "perPage": per_page},
    }).encode("utf-8")
    req = urllib.request.Request(
        API_URL, data=body, method="POST",
        headers={"Content-Type": "application/json", "Accept": "application/json",
                 "User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 429:
            wait = int(e.headers.get("Retry-After", "60"))
            wait = min(max(wait, 1), 120)
            print(f"Rate limited (429). Waiting {wait}s and retrying once...", file=sys.stderr)
            time.sleep(wait)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        if e.code == 403:
            raise SystemExit(
                "AniList returned 403 (CDN block for this IP). Stop and fall back "
                "to web search instead of retrying."
            )
        raise


def normalize(media):
    """Turn one AniList media object into the flat candidate shape the scorer uses."""
    title = media.get("title") or {}
    start = media.get("startDate") or {}
    start_iso = None
    if start.get("year") and start.get("month") and start.get("day"):
        start_iso = f"{start['year']:04d}-{start['month']:02d}-{start['day']:02d}"
    tags = [t["name"] for t in (media.get("tags") or []) if not t.get("isMediaSpoiler")]
    studios = [n["name"] for n in ((media.get("studios") or {}).get("nodes") or [])]
    nxt = media.get("nextAiringEpisode") or {}
    return {
        "anilist_id": media.get("id"),
        "title_native": title.get("native"),
        "title_romaji": title.get("romaji"),
        "title_english": title.get("english"),
        "format": media.get("format"),
        "status": media.get("status"),
        "season": media.get("season"),
        "season_year": media.get("seasonYear"),
        "start_date": start_iso,
        "episodes": media.get("episodes"),
        "duration_min": media.get("duration"),
        "genres": media.get("genres") or [],
        "tags": tags,
        "average_score": media.get("averageScore"),
        "popularity": media.get("popularity"),
        "source": media.get("source"),
        "is_sequel": any(e.get("relationType") == "PREQUEL"
                         for e in ((media.get("relations") or {}).get("edges") or [])),
        "studios": studios,
        "description": (media.get("description") or "")[:500],
        "cover_image": (media.get("coverImage") or {}).get("large"),
        "site_url": media.get("siteUrl"),
        "next_airing_at": nxt.get("airingAt"),
        "next_airing_episode": nxt.get("episode"),
    }


def candidates_from_response(payload):
    page = (payload.get("data") or {}).get("Page") or {}
    return [normalize(m) for m in page.get("media") or []], page.get("pageInfo") or {}


def fetch_season(season, year, delay=2.0, max_pages=4):
    out, page = [], 1
    while page <= max_pages:
        payload = fetch_page(season, year, page)
        cands, info = candidates_from_response(payload)
        out.extend(cands)
        if not info.get("hasNextPage"):
            break
        page += 1
        time.sleep(delay)
    return out


def to_markdown(cands):
    lines = []
    for c in cands:
        name = c["title_native"] or c["title_romaji"] or "?"
        lines.append(f"- {name} ({c['title_romaji'] or ''}) - starts {c['start_date'] or 'TBA'}"
                     f" - genres: {', '.join(c['genres'])} - {c['site_url'] or ''}")
    return "\n".join(lines) + ("\n" if lines else "")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--season", choices=["WINTER", "SPRING", "SUMMER", "FALL"])
    ap.add_argument("--year", type=int)
    ap.add_argument("--input", help="Parse a saved AniList JSON response instead of calling the API")
    ap.add_argument("--out", help="Write candidates JSON here (default: stdout)")
    ap.add_argument("--format", choices=["json", "markdown"], default="json")
    args = ap.parse_args(argv)

    if args.input:
        with open(args.input, encoding="utf-8") as f:
            cands, _ = candidates_from_response(json.load(f))
    else:
        if not args.season or not args.year:
            ap.error("--season and --year are required unless --input is given")
        cands = fetch_season(args.season, args.year)

    text = to_markdown(cands) if args.format == "markdown" else json.dumps(cands, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Wrote {len(cands)} candidates to {args.out}", file=sys.stderr)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
