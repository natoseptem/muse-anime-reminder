# muse-anime-reminder

An agent skill following the open [Agent Skills](https://agentskills.io)
standard (`SKILL.md` with YAML frontmatter), usable by Muse and other agents
that read `SKILL.md` skills. It:

1. **Learns your taste once** — 15 questions, each answered *yes*, *no*, or
   *neither* (好き / 苦手 / どちらでもない), grouped by axis rather than genre
   alone: world and genre, tone and feeling, story and characters, production
   quality, and format (originals vs. sequels, series length).
2. **Recommends ~10 anime before each season** — a few weeks before a season
   starts (e.g. late December for the Winter season), it fetches that season's
   lineup from the [AniList API](https://docs.anilist.co/), scores every show
   against your answers, and presents about 10 picks, each with the reason it
   matches you.
3. **Reminds you about your picks** — for every show you decide to watch, it
   tracks the first broadcast date and reminds you starting **one week
   before** it airs, rechecking the date as it approaches and moving the
   reminder if the date moves.
4. **Optionally, an intro video of the picks** — after the list, the agent
   offers to make a short video introducing each pick (official key visual
   first, then title, start date and recommendation points, with a progress
   bar per show and narration when text-to-speech is available). This needs
   a video-making skill or tool in the agent's environment, such as
   [HyperFrames](https://github.com/heygen-com/hyperframes); without one,
   the agent still mentions that the option exists. The video is for private
   viewing, since key visuals are copyrighted artwork.

## Install

Keep the folder name `muse-anime-reminder` — the skill's `name` in the
`SKILL.md` frontmatter must match its folder.

- **Muse**: paste this repo's URL into the chat and ask Muse to add the
  skill.
- **Agents that read a skills directory** (Grok Build, Claude Code, Codex,
  Cursor, and similar): clone this repo into that agent's skills folder, for
  example `git clone https://github.com/natoseptem/muse-anime-reminder ~/.grok/skills/muse-anime-reminder`
  (Grok Build), `~/.claude/skills/` (Claude Code), or `~/.agents/skills/`
  (shared by several agents).
- **Cloud agents with saved skills** (Grok Bot, dots, and similar): give the
  agent this repo's URL, or paste `SKILL.md`, and ask it to save it as a
  skill.

The seasonal pass and broadcast reminders need an agent with persistent
storage and a scheduler; without those, the questions and recommendations
still work when you ask.

## Layout

| Path | What it is |
| --- | --- |
| `SKILL.md` | The skill instructions an agent follows |
| `skill.yaml` | Muse skill metadata (name, title, description, category); other agents use the `SKILL.md` frontmatter and can ignore this file |
| `references/preference-questions.md` | The 15 questions (EN + JA) and how answers map to AniList genres/tags |
| `references/anilist-api.md` | AniList API notes: endpoint, seasons, fields, rate limits, fallbacks |
| `references/intro-video.md` | Format for the optional intro video of the picks (key visual first, progress bar, narration, artwork rights) |
| `scripts/anilist_season.py` | Fetches one season's lineup from AniList and flattens it to candidate JSON (stdlib only, no API key) |
| `scripts/score_candidates.py` | Ranks candidates against your answers and prints picks with reasons |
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
