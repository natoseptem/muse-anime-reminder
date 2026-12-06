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

| id | Question (English gloss) | Question (Japanese) | Feeds AniList |
| --- | --- | --- | --- |
| q01_action | Do you like action and battle focused shows? | アクションやバトルが中心の作品は好き？ | genre Action, tags War, Swordplay, Martial Arts |
| q02_romance | Do you like romance and romantic comedy? | 恋愛やラブコメは好き？ | genre Romance |
| q03_slice_of_life | Do you like slice of life and healing (iyashikei) shows? | 日常系や癒し系は好き？ | genre Slice of Life, tag Iyashikei |
| q04_comedy | Do you want to laugh with comedy and gag shows? | コメディやギャグで笑える作品が見たい？ | genre Comedy |
| q05_scifi | Do you like science fiction, including mecha and space? | SF（メカや宇宙ものを含む）は好き？ | genres Sci-Fi, Mecha, tags Space, Time Travel, Cyberpunk |
| q06_fantasy | Do you like fantasy, including isekai? | ファンタジー（異世界ものを含む）は好き？ | genre Fantasy, tags Isekai, Magic |
| q07_mystery | Do you like mystery, suspense and psychological shows? | ミステリー、サスペンス、心理ものは好き？ | genres Mystery, Psychological, Thriller |
| q08_horror | Are you fine with, or do you like, horror and grotesque shows? | ホラーやグロテスクな作品は平気、または好き？ | genre Horror, tag Gore |
| q09_sports | Do you like sports and heated competition shows? | スポーツや熱い勝負ものは好き？ | genre Sports |
| q10_music | Do you like music, band and idol shows? | 音楽、バンド、アイドルものは好き？ | genre Music, tags Band, Idol |
| q11_drama | Do you like tear-jerking and human drama? | 泣けるドラマや人間ドラマは好き？ | genre Drama, tag Tragedy |
| q12_dark | Are you fine with, or do you like, dark and heavy themes such as death and war? | 死や戦争など、ダークで重いテーマの作品も好き？ | tags War, Gore, Survival, Dystopian |
| q13_moe_cast | Do you like shows centred on cute female casts (moe)? | かわいい女の子中心のキャストの作品は好き？ | tag Cute Girls Doing Cute Things |
| q14_original | Do you prefer brand new original works over sequels and adaptations? | 続編や原作ものより、新作のオリジナル作品を優先したい？ | source ORIGINAL bonus, sequel penalty |
| q15_short_series | Do you prefer shows that finish in one cour (about 12 episodes)? | 1クール（12話前後）で完結する作品を優先したい？ | episodes 14 or fewer bonus, 24 or more penalty |

The exact genre and tag mapping used for scoring lives in
`scripts/score_candidates.py` (`MAPPING`). Keep this table and that mapping in
sync when either changes.

Before these questions, the agent has already asked which streaming services
the user subscribes to and, with approval, drafted suggestions from their
viewing history (see SKILL.md and `references/history-import.md`). When a
suggestion exists for a question, show it with the question and let the user
confirm or change it. The user's pick always wins.

After the answers, also ask one short optional question, clearly marked as
optional and not part of the 15. Record the answer in the same file, outside
the q01 to q15 keys:

- `excluded`: genres or themes the user never wants recommended, even when a
  question above said yes. Treat these as hard filters, not score penalties.

The saved `services` list is used only to annotate where a picked show can
be watched in the user's country, never to change the ranking.
