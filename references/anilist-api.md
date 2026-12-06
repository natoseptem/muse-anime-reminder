# AniList API notes

Verified against the official docs on 2026-12-06.

## Endpoint

- GraphQL, POST `https://graphql.anilist.co`, JSON body `{"query": ..., "variables": {...}}`.
- Public read data needs no API key and no login. Do not ask the user for an
  AniList account or token for the basic flow in this skill.
- Docs: https://docs.anilist.co/ and the reference at https://docs.anilist.co/reference

## Seasons

AniList `MediaSeason` values and their months:

- `WINTER`: January to March. Lineup work starts in late December.
- `SPRING`: April to June. Lineup work starts in late March.
- `SUMMER`: July to September. Lineup work starts in late June.
- `FALL`: October to December. Lineup work starts in late September.

Query with `season` and `seasonYear`. A season's lineup is incomplete until a
few weeks before it starts, and start dates keep changing, so re-fetch rather
than trusting an old snapshot.

## Fields that matter here

From `Page.media(season, seasonYear, type: ANIME, format: TV, sort: POPULARITY_DESC)`:

- `title { romaji english native }`, `siteUrl`, `coverImage { large }`
- `startDate { year month day }`: any part can be null before announcement.
  A null day means the date is not fixed yet. Never invent a day.
- `genres` and `tags { name rank isMediaSpoiler }`: the scoring vocabulary.
  Skip spoiler tags when scoring or explaining.
- `averageScore` and `popularity`: pre-season these are often null or low.
  Use popularity only as a tiebreaker, never as the main ranking signal.
- `source`: `ORIGINAL`, `MANGA`, `LIGHT_NOVEL`, and so on.
- `relations { edges { relationType } }`: a `PREQUEL` edge means the show is
  a sequel.
- `nextAiringEpisode { airingAt episode }`: `airingAt` is a Unix timestamp
  for the next episode, the most reliable broadcast moment AniList offers.
  For a not yet started show this is episode 1 once scheduled.
- `airingSchedule`: per episode schedule, useful when a watchlist entry needs
  its exact first broadcast rechecked close to the date.

`scripts/anilist_season.py` already requests all of these and flattens them
into the candidate JSON that `scripts/score_candidates.py` consumes.

## Limits and failure handling

- Rate limit: 90 requests per minute normally, temporarily degraded to 30 per
  minute as of the docs check on 2026-12-06. Read `X-RateLimit-Remaining` when
  available, keep to one page request every couple of seconds, and on a 429
  wait for the `Retry-After` seconds and retry at most once per run.
- A 403 means the caller's IP is blocked by AniList's CDN. Retrying does not
  fix it. Stop, tell the user the API was unreachable, and fall back to web
  search for that run: official season roundups and the shows' official sites
  for titles and start dates. Mark any date that came from search results as
  unverified until an official page confirms it.
- Broadcast dates and times on AniList are the Japanese broadcast where one
  exists. Streaming start times in the user's country can differ by hours to
  weeks. When the user names their services, verify the streaming start on the
  service or the show's official site before promising a reminder time.

## Fallback sources for web search

- The show's official website and official social account, for the exact
  first broadcast date, station and streaming start. These outrank AniList
  when they disagree.
- Season roundup pages from anime news sites in the user's language, for
  titles AniList has not listed yet.
- The streaming services the user uses, for local availability and start
  dates.
