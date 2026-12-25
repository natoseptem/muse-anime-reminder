---
name: muse-anime-reminder
description: Learns a user's anime taste with 15 yes/no/neutral questions, recommends about 10 shows from the AniList API before each anime season (Winter, Spring, Summer, Fall), and reminds them starting one week before the first broadcast of each show they pick. Use when a user wants seasonal anime recommendations, asks what to watch next season, or wants reminders for upcoming anime broadcasts.
license: MIT
compatibility: Needs persistent per-user storage for the answers and watchlist, internet access for the AniList API (no key required), and a scheduler or reminder feature for the seasonal pass and broadcast reminders. Python 3 (standard library only) runs the bundled scripts; without it, fetch and rank via the AniList API notes in references/ instead.
---

# Anime Season Reminder

Use this skill to learn what anime a user likes, recommend about 10 shows before each new season starts, and remind them about the shows they pick starting one week before the first broadcast.

## On first use, learn the user's taste

- Check the saved answers first, in the state location described below. Run the question pass only when no answers exist yet, or when the user asks to redo it.

- Ask the 15 questions in [the preference questions](references/preference-questions.md) one at a time, in the user's language. Present each question on its own with the three answers as selectable choices the user can tap or pick (yes, no, or neutral), and wait for the answer before asking the next question. Never present the whole list of questions at once.

- Record a skipped question as neutral. Do not add follow-up questions to the pass, and do not recommend anything until the pass is done.

- Ask the two optional questions at the end of that reference (hard exclusions and streaming services the user uses) and save those answers beside the 15.

- Summarise the resulting taste profile back to the user in two or three plain sentences, so they can correct it before it drives a season of picks.

## Store the state outside this repo

- Keep the user's answers, watchlist and reminder state in the agent's own persistent storage for that user, never inside this skill folder and never committed to this repository.

- Save the answers as `anime-reminder/answers.json` with the question ids from the reference as keys, and the watchlist as `anime-reminder/watchlist.json` in the shape of [the watchlist example](examples/watchlist.example.json).

- Re-read the saved state at the start of every run. A user's taste and picks belong to them, so show or delete that state whenever they ask.

## Before each season, recommend about 10 shows

- Work to this calendar, in the user's timezone. Start the recommendation pass about two to three weeks before the season starts, and finish it before the season starts.

  - Winter season (January to March): recommend in the second half of December.
  - Spring season (April to June): recommend in the second half of March.
  - Summer season (July to September): recommend in the second half of June.
  - Fall season (October to December): recommend in the second half of September.

- When the user installs this skill mid-season, offer the current season's pass right away instead of waiting for the next one.

- Fetch the season lineup from the AniList API with `scripts/anilist_season.py`, for example `python3 scripts/anilist_season.py --season WINTER --year 2027 --out candidates.json`. Read [the AniList notes](references/anilist-api.md) before the first fetch, for rate limits and failure handling.

- Rank the lineup with `scripts/score_candidates.py` against the saved answers, for example `python3 scripts/score_candidates.py --candidates candidates.json --answers answers.json --top 15`, then choose about 10 from the top of that ranking.

- Apply the saved hard exclusions as a filter before ranking, not as a score penalty.

- Present each pick with its Japanese title, its start date or an honest "date not announced yet", its genres, one line on the premise, and the reason it matches this user's answers, using the reasons the scorer prints.

- Keep the list to about 10. Add at most two wildcards that score lower but add variety, and label them as wildcards.

- End the list by asking which shows the user will watch. Accept titles, list numbers, or "all of them", and treat anything not chosen as not picked.

- If the AniList fetch fails, follow the fallback in the AniList notes and say plainly that this season's list came from web search, with any unverified dates marked as unverified.

## Offer an intro video of the picks

- After presenting the list, offer once to also make a short intro video of the picks (key visual, title, start date and recommendation points per show, with narration when text-to-speech is available). Follow the format in [the intro video notes](references/intro-video.md): the key visual is fully visible from the first moment of each scene, the text follows after it, and a progress bar at the bottom shows how long each show is displayed.

- If your environment has a video-making skill or tool (for example HyperFrames, which renders HTML compositions to MP4), propose making the video with it and, when the user agrees, build and render it in that format.

- If your environment has no video-making capability, still tell the user briefly that such a video is possible — for example by installing an open-source HTML-to-video renderer such as HyperFrames, or by using an agent that has one — so they know the option exists. Mention it once, in one or two lines, and do not push an install they did not ask for.

- Key visuals are the shows' official artwork. Make the video for the user's private viewing by default, never use official PV or MV footage, and if the user wants to publish the video, point out that the artwork is copyrighted and credits and official links should be included.

## Turn picks into reminders

- Save every picked show to the watchlist with its AniList id, first broadcast date, and where that date came from.

- For each picked show, set a reminder for 7 days before the first broadcast, at a time of day the user is usually awake in their timezone, using your scheduler or reminder feature (in Muse, a one-time `cron.add` job).

- Add a second reminder on the day before the broadcast when the user wants one. Default to the one-week reminder alone when they have no stated preference.

- When the first broadcast date is not fixed yet, set no dated reminder. Instead set a weekly recheck for that show, starting one month before its season, and turn it into the one-week reminder as soon as a date is confirmed.

- In each reminder message, name the show, the broadcast date and time, and where the user can watch it when that is known. Keep it to one short message per show.

## Recheck dates and handle changes

- Recheck each picked show's date once about a month before its season, and again when the one-week reminder fires, using `nextAiringEpisode` from AniList or the show's official site.

- When a date moves, move the reminders with it and tell the user about the change in the next message you send them. Do not leave a reminder pointing at a date you already know is wrong.

- When a picked show is delayed past its season or cancelled, say so once, remove its reminders, and offer the highest ranked show the user did not pick as a replacement.

- After the season ends, clear that season's watchlist entries and reminders, and keep only the answers for the next season.

## Set up the season rhythm

- After the first recommendation pass, set a recurring seasonal job that starts each pass on the calendar above, so the user does not have to ask each season, using your recurring schedule feature (in Muse, `cron.add`). If you have no scheduler, tell the user plainly that the seasonal pass and reminders need them to ask each time.

- Make each seasonal job self-contained. Name the season to fetch, the state files to read, and the instruction to stay silent when a pass was already delivered for that season.

- Never enter, buy or sign the user up for anything as part of this skill. The only outside calls are the AniList API and web searches.

## Requirements

- Persistent per-user storage for `answers.json` and `watchlist.json`, kept outside this skill folder.

- Internet access for the AniList API (no key required) and, as a fallback, web search.

- A scheduler or reminder feature for the seasonal pass and the broadcast reminders. Without one, run the pass when the user asks and say so plainly.

- Python 3 (standard library only) to run the bundled scripts. Without it, follow `references/anilist-api.md` to fetch the lineup and rank it by the same mapping the scorer uses.

## Websites

- [AniList](https://anilist.co/) for a show's page, artwork and community score once it exists. The API, not the website, is the data source for this skill.

- The show's official website, for the exact first broadcast date and streaming start when AniList and the official site disagree. The official site wins.
