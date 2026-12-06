# muse-anime-reminder

An agent skill (for Muse and other agents that read `SKILL.md` skills) that:

1. **Learns your taste once** — first it asks which streaming services you
   subscribe to (Prime Video, Netflix, dアニメストア, DMM TV, ABEMA, …) and,
   only with your per-service approval, drafts a taste profile from your
   viewing history or watchlist on those services. Then it asks 15 questions,
   each answered *yes*, *no*, or *neither* (好き / 苦手 / どちらでもない),
   with any history-based suggestion shown for you to confirm or change. The
   questions cover action, romance, slice of life, SF, fantasy, horror
   tolerance, dark themes, originals vs. sequels, series length, and more.
2. **Recommends ~10 anime before each season** — a few weeks before a season
   starts (e.g. late December for the Winter season), it fetches that season's
   lineup from the [AniList API](https://docs.anilist.co/), scores every show
   against your answers, and presents about 10 picks, each with the reason it
   matches you.
3. **Reminds you about your picks** — for every show you decide to watch, it
   tracks the first broadcast date and reminds you starting **one week
   before** it airs, rechecking the date as it approaches and moving the
   reminder if the date moves.

## Layout

| Path | What it is |
| --- | --- |
| `SKILL.md` | The skill instructions an agent follows |
| `skill.yaml` | Skill metadata (name, title, description, category) |
| `references/preference-questions.md` | The 15 questions (EN + JA) and how answers map to AniList genres/tags |
| `references/anilist-api.md` | AniList API notes: endpoint, seasons, fields, rate limits, fallbacks |
| `references/history-import.md` | Learning taste from subscription viewing history: what each service exposes, consent and privacy rules, signal weights |
| `scripts/anilist_season.py` | Fetches one season's lineup from AniList and flattens it to candidate JSON (stdlib only, no API key) |
| `scripts/score_candidates.py` | Ranks candidates against your answers and prints picks with reasons |
| `scripts/profile_from_history.py` | Turns AniList-matched viewing history into suggested answers for the 15 questions |
| `examples/answers.example.json` | Example answers file |
| `examples/watchlist.example.json` | Example watchlist state file |
| `tests/fixtures/sample_response.json` | Synthetic AniList response for offline testing |

## Quick test (offline, no network)

```bash
python3 scripts/anilist_season.py --input tests/fixtures/sample_response.json --out /tmp/candidates.json
python3 scripts/score_candidates.py --candidates /tmp/candidates.json --answers examples/answers.example.json --top 10
```

## Live fetch

```bash
python3 scripts/anilist_season.py --season WINTER --year 2027 --out candidates.json
```

AniList's public API needs no key. It is rate limited (90 requests/minute,
temporarily 30/minute), and some networks get a CDN 403 — the skill tells the
agent to fall back to web search in that case rather than retry.

## Privacy

Your answers and watchlist are **your** data. The skill instructs agents to
store them in their own per-user persistent storage, never inside this repo,
and to show or delete them on request.

## License

MIT — see `LICENSE`.
