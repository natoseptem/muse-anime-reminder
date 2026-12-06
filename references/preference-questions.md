# Preference questions (ask once, on first use)

Ask these 15 questions exactly once, when the skill is first used and no saved
answers exist. Ask them in the user's language, strictly one at a time: show
one question with its three choices as selectable options, wait for the
user's pick, record it, then ask the next question. Never show the whole list
at once, and let the user answer each with one of three choices only:

- `yes` (はい / 好き・見たい)
- `no` (いいえ / 苦手・見たくない)
- `neutral` (どちらでもない)

Do not ask follow-up questions during this pass. If the user skips a question,
record it as `neutral`. Save the answers as JSON in the user's own persistent
storage (see SKILL.md, "Store the state outside this repo"), keyed by the
question ids below. The user can redo the questions at any time on request,
which replaces the saved answers.

Ask in the order listed. The set is grouped by axis, not by genre alone:
world and genre (1 to 4), tone and feeling (5 to 9), story and characters
(10 to 12), craft (13), and format (14 to 15).

Version 2 (2026-12-06) consolidated the v1 genre questions to make room for
story, emotion, character and production axes: v1 q05_scifi and q06_fantasy
merged into q16_otherworld, v1 q09_sports and q10_music merged into
q17_dedication, and v1 q07_mystery and q11_drama were replaced by q18_plot
and q19_emotional. When migrating a v1 answers file, carry over the ids that
kept their meaning, set a merged question from its sources only when they
agree, and ask the merged, replaced and new questions again.

| # | id | Question (English gloss) | Question (Japanese) | Feeds AniList |
| --- | --- | --- | --- | --- |
| 1 | q01_action | Do you like action and battle focused shows? | アクションやバトルが中心の作品は好き？ | genre Action, tags War, Swordplay, Martial Arts |
| 2 | q16_otherworld | Do you like non-everyday worlds, such as SF and fantasy (including mecha, space and isekai)? | SFやファンタジーなど、非日常の世界観の作品は好き？（メカ・宇宙・異世界を含む） | genres Sci-Fi, Fantasy, Mecha, tags Isekai, Space, Magic |
| 3 | q02_romance | Do you like romance and romantic comedy? | 恋愛やラブコメは好き？ | genre Romance |
| 4 | q03_slice_of_life | Do you like slice of life and healing (iyashikei) shows? | 日常系や癒し系は好き？ | genre Slice of Life, tag Iyashikei |
| 5 | q04_comedy | Do you want to laugh with comedy and gag shows? | コメディやギャグで笑える作品が見たい？ | genre Comedy |
| 6 | q17_dedication | Do you like stories about people devoted to one pursuit, such as sports, music, bands or idols? | スポーツや音楽・バンド・アイドルなど、何かに打ち込む人たちの物語は好き？ | genres Sports, Music, tags Band, Idol |
| 7 | q19_emotional | Do you like shows that move you strongly, including tear-jerkers? | 泣ける作品など、感情を強く揺さぶられる作品は好き？ | genre Drama, tags Tragedy, Coming of Age |
| 8 | q12_dark | Are you fine with, or do you like, dark and heavy themes such as death and war? | 死や戦争など、ダークで重いテーマの作品も好き？ | tags War, Gore, Survival, Dystopian |
| 9 | q08_horror | Are you fine with, or do you like, horror and grotesque shows? | ホラーやグロテスクな作品は平気、または好き？ | genre Horror, tag Gore |
| 10 | q18_plot | Do you like tightly plotted stories with foreshadowing and twists, such as mystery and suspense? | ミステリーやサスペンスなど、伏線やどんでん返しのある緻密なストーリーは好き？ | genres Mystery, Thriller, tags Detective, Conspiracy |
| 11 | q20_character | Do you like shows that carefully depict character growth and changing relationships? | キャラの成長や人間関係の変化が丁寧に描かれる作品は好き？ | tags Coming of Age, Found Family, Family Life |
| 12 | q13_moe_cast | Do you like shows centred on cute female casts (moe)? | かわいい女の子中心のキャストの作品は好き？ | tag Cute Girls Doing Cute Things |
| 13 | q21_production | Do you weigh production quality (animation, direction, music) when choosing what to watch? | 作画・演出・音楽など、制作のクオリティを重視して作品を選ぶ？ | community average score, when one exists |
| 14 | q14_original | Do you prefer brand new original works over sequels and adaptations? | 続編や原作ものより、新作のオリジナル作品を優先したい？ | source ORIGINAL bonus, sequel penalty |
| 15 | q15_short_series | Do you prefer shows that finish in one cour (about 12 episodes)? | 1クール（12話前後）で完結する作品を優先したい？ | episodes 14 or fewer bonus, 24 or more penalty |

The exact genre and tag mapping used for scoring lives in
`scripts/score_candidates.py` (`MAPPING`). Keep this table and that mapping in
sync when either changes.

After the answers, also ask two short optional questions, clearly marked as
optional and not part of the 15. Record the answers in the same file, outside
the q01 to q15 keys:

- `excluded`: genres or themes the user never wants recommended, even when a
  question above said yes. Treat these as hard filters, not score penalties.
- `services`: streaming services the user actually uses (for example dアニメ
  ストア, Netflix, Amazon Prime Video, Disney+, U-NEXT, ABEMA). Use them only
  to annotate where a picked show can be watched in the user's country, never
  to change the ranking.
