# Intro video format

An optional extra after the seasonal recommendation list: a short video that
introduces the picks one by one. Offer it once, as described in SKILL.md. This
format was settled with the skill's author after watching a first cut; keep
the two marked points even when the tool or layout differs.

## Structure (16:9, e.g. 1920x1080)

1. **Title card** — season, "recommended 10" (or however many), one line on
   how they were chosen, and the date the broadcast info is as of.
2. **One scene per show**, in list order, numbered (01 / 10, ...):
   - The show's official key visual on one side, over a blurred, darkened
     copy of itself so any aspect ratio fills the frame gracefully.
   - **Key visual first.** It is fully visible from the first moment of the
     scene (a fade of at most ~0.35 s); the number, title, start-date chip,
     genre chip and recommendation points fade or slide in only after it,
     starting around 0.5 s in. The first impression should come from the
     artwork, then the information. Do not stretch the key visual's fade
     across the scene.
   - Two short recommendation-point lines, the same reasons given in the
     text list.
   - A slow zoom on the key visual (about 1.00 to 1.04 across the scene) is
     fine; it must not delay the artwork becoming readable.
   - **Progress bar.** A thin bar along the bottom edge fills linearly
     across the scene, so the viewer can see how long this show is displayed
     and when the next one comes. Apply it to the title and closing cards
     too, for consistency.
3. **Closing card** — ask which shows they will watch, and note that
   reminders start one week before broadcast for the shows they pick.

## Narration (optional)

- When text-to-speech is available, narrate one short segment per scene:
  number, title, start date, and the recommendation points in one or two
  sentences, in the user's language.
- Size each scene to its narration plus about 1.4 s of padding (minimum
  ~6 s), starting the voice about 0.4 s into the scene. Ten shows land
  around two to three minutes.
- Without narration, give each show a fixed ~7 s.

## Artwork and rights

- Use each show's official key visual (that season's visual for sequels when
  one exists). Record the source page of every image you fetch.
- Never use official PV or MV footage.
- The video is for the user's private viewing by default. If they want to
  publish it, say plainly that the key visuals are copyrighted artwork and
  that credits and links to the official sites should be included; a small
  credit line on the closing card is a good default either way.

## Tools

- Any HTML-to-video renderer works; the reference cut was made with
  [HyperFrames](https://github.com/heygen-com/hyperframes) (open source,
  HTML/CSS/JS compositions rendered to MP4, needs Node.js 22+ and FFmpeg).
- Check a few rendered frames (scene starts, mid-scene) before the full
  render, especially that the key visual is already fully visible at each
  scene start and the progress bar is filling.
