# GRE Vocabulary Mountains — Nepali Guide (data)

1,505 words · 62 mountains · 7 files · no duplicates

## Format (parse-friendly)
- `## Mxx A ↔ B` = mountain (meaning family; + side ↔ − side)
- `### + / − Cluster (pos) [E|N]` = cluster
  - `+` = first side of the mountain, `−` = opposite side, no sign = neutral noun group
  - `pos`: v = verb, adj = adjective, n = noun (one part of speech per cluster)
  - `[E]` = near-interchangeable in common use, `[N]` = related but nuanced
- `- word | नेपाली | context; context` = one entry
- Nepali glosses are memory aids; learn the English nuance.

## Files & mountains
| File | Words | Mountains |
|---|---|---|
| 01_emotion_temperament.md | 248 | M01 Calm↔Provoke · M02 Joy↔Gloom · M03 Enthusiasm↔Apathy · M04 Composure↔Volatility · M05 Friendly↔Grumpy · M06 Generous↔Greedy · M07 Kind↔Cruel · M08 Hostility↔Goodwill · M09 Fear↔Courage · M10 Pride↔Humility · M11 Servility↔Defiance · M12 Stubborn↔Yielding · M13 Diligent↔Lazy · M14 Careful↔Careless |
| 02_mind_judgment.md | 213 | M15 Wisdom↔Folly · M16 Naive↔Worldly · M17 Skill↔Clumsiness · M18 Knowing↔Ignorant · M19 Reasoning↔Fallacy · M20 Objective↔Biased · M21 Certainty↔Doubt · M22 Clear↔Obscure · M23 Simple↔Complex · M24 Prove↔Disprove |
| 03_speech_communication.md | 204 | M25 Concise↔Wordy · M26 Reserved↔Outspoken · M27 Eloquent↔Dull · M28 Praise↔Criticism · M29 Persuade↔Deter · M30 Honest↔Deceptive · M31 Secret↔Revealed |
| 04_morality_power_society.md | 196 | M32 Virtue↔Vice · M33 Guilt↔Innocence · M34 Power↔Weakness · M35 Help↔Hinder · M36 Agreement↔Conflict · M37 Polite↔Rude |
| 05_change_quantity_value.md | 329 | M38 Change↔Permanence · M39 Growth↔Decline · M40 Beginning↔End · M41 Time & Signs · M42 Plenty↔Scarcity · M43 Value & Relevance · M44 Same↔Different · M45 Senses, Body & Setting |
| 06_gap_fill.md | 260 | M46 Difficult↔Easy · M47 Risk↔Protection · M48 Foresight & Timing · M49 Seeming↔Actual · M50 Contentment↔Discontent · M51 Anger, Grief, Surprise & Nerve · M52 Approval↔Disapproval · M53 Permit↔Forbid · M54 Replace, Avoid & Pause · M55 Spend↔Save, Money · M56 Ideas & Argument · M57 Humor↔Gravity · M58 Learning↔Confusion · M59 People & Roles · M60 Restraint↔Indulgence · M61 Manner of Acting |
| 07_secondary_meanings.md | 55 | M62 Secondary Meanings (everyday words with a GRE-specific sense; gloss gives that sense) |

## Study groups (`groups/g1–g7.md`) — used by the app
- Same 1,505 words regrouped into 57 mountains, 733 meaning lines
- `### 1S Title` = synonym page, `### 1A Title` = its antonym page (same number = pair)
- `> note` under each page title = when this whole word family is used
- `- word / word | नेपाली | nuance — examples` = words on one line share (nearly) the same meaning; the nuance says when to pick them

## Streamlit app (`app.py`)
- **Learning:** one page per group (S, then its A page); antonyms listed at the bottom; "Hide meanings" self-test; page saved in the URL
- **Quiz:** match 5 words to 5 meanings; Mountain-wise or Random
- Run on PC: `python -m streamlit run app.py`
- Open on iPhone (same Wi-Fi): `python -m streamlit run app.py --server.address 0.0.0.0`, then open the "Network URL" it prints (e.g. http://10.x.x.x:8501) in Safari
- Edit the `.md` files → app picks up changes on restart

## Notes
- Words with two GRE senses carry both in the gloss (e.g. pique, sanction, belie, defer, intimate).
- Next step (later): app/flashcards can parse lines starting with `- `.
