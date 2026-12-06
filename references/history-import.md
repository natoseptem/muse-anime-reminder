# Learning taste from subscription viewing history

Checked on 2026-12-06. None of these services offers a public API for a
user's viewing history, and there is no connector for them. Every route below
goes through the user's own logged-in browser session, or through a file the
user downloads themselves. Both are fine. Anything else is not.

## What exists, per service

| Service | Signal available | How the agent can read it |
| --- | --- | --- |
| Netflix | Viewing activity per profile, plus ratings and My List | The account page offers "Download all" as CSV on the viewing activity page. The user can download it and hand it over, or the agent reads the page in the user's logged-in browser. |
| Amazon Prime Video | Watch history and Watchlist in the account's Prime Video settings | Read in the user's logged-in browser. No export file. |
| dアニメストア | Viewing history, my list, and completed works on My Page | Read in the user's logged-in browser (dアカウント login). No export file. |
| DMM TV | Viewing history and purchased or rented titles | Read in the user's logged-in browser. No export file. |
| ABEMA | My list and viewing history | Read in the user's logged-in browser or app. No export file. |
| AniList or MyAnimeList account, if the user has one | Completed, watching, dropped and scored lists | Best source of all. AniList exposes list data through the same GraphQL API, with the user's own scores. Ask about this before scraping any streaming service. |

Pages and menus change. When a page cannot be found or a service blocks the
browser, stop for that service and say so. Do not work around login walls,
CAPTCHAs beyond the normal flow, or a service's refusal.

## Consent and privacy rules

- Ask which services the user subscribes to first, and record only the names.
  That list is also useful later, for saying where a picked show streams.

- Offer the history import per service, and import only from services the
  user explicitly approves, one approval per service.

- Read titles and, where shown, ratings, completion and list membership only.
  Never read payment details, account settings, messages, or other profiles.

- When an account has several profiles, ask which profile is the user's own
  and read only that one. Family members' history poisons the profile.

- Store the aggregate tendencies, not the raw history, unless the user asks
  to keep the title list. Show the user what was read and what was inferred,
  and delete any of it on request.

- The user logging in is part of the normal browser flow. Never ask for a
  password in chat, and never store one.

## How strong each signal is

History is evidence of behaviour, not of liking. Weight it accordingly:

- `rated_high` (a high score or thumbs up the user gave): strongest positive.
- `watchlist` (saved to watch later): positive, shows intent.
- `completed` (watched to the end): positive.
- `watching` or a plain history entry with unknown depth: weak positive.
- `dropped` (started and abandoned early, or an explicit dropped status):
  negative, but weaker than a stated "no" in the questions. People drop
  shows for time reasons too.

A title in the history that is not anime (a drama, a film, a variety show)
says little about anime taste. Match titles against AniList and keep only
anime, unless the user says otherwise.

## Turning titles into a draft profile

1. Collect title names, with their signal, from the approved services.

2. Match each anime title to AniList (search by Japanese or romaji title)
   and attach its genres and tags. Unmatched titles are listed for the user
   and otherwise ignored, never guessed.

3. Run `scripts/profile_from_history.py` with the matched list. It reuses the
   same genre and tag mapping as the scorer and prints a suggested answer
   (yes, no or neutral) per question, with the score behind it.

4. Present the suggestions inside the normal 15-question pass: for each
   question, show the suggested answer and let the user confirm or change it
   with the same selectable choices. A confirmed or changed answer from the
   user always overrides the suggestion.

5. Two questions cannot be inferred from history: q14_original and
   q15_short_series. The script leaves them neutral. Always ask those two
   directly.

Input shape for the script (one object per title):

```json
[
  {"title": "Example", "genres": ["Action"], "tags": ["War"],
   "signal": "completed"}
]
```

Signals: `rated_high`, `watchlist`, `completed`, `watching`, `history`,
`dropped`.
