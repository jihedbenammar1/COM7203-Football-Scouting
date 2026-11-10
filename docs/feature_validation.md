# Feature validation

**Date:** 10 November 2026
**Script:** `src/build_player_features.py`
**Tests:** `tests/test_player_features.py`
**Summary file:** `data/processed/phase2c_feature_summary.json` (gitignored; rebuilt by the script)

Synthetic tests are labelled in the test module and use invented rows. England checks rebuild the table from `matches_England.json`, `players.json`, and `events_England.json`. D029 is still Provisional. These checks do not record a student acceptance of that decision.

## Checks

| # | Check | Result |
|---|---|---|
| 1 | Unique match, team, and player keys | 13,668 rows, 0 duplicate keys |
| 2 | Match, team, and player links | Every feature row is a Phase 2B participation row. Competition 364 and season 181150 on every row. 0 orphan events |
| 3 | Player-match totals reconcile with season totals | For each count field, the sum of season rows equals the sum of confirmed on-pitch match rows |
| 4 | Accurate and inaccurate passes sum to pass attempts | 0 partition failures on England rows. A synthetic pass with no accuracy tag is flagged and not called accurate |
| 5 | Ratios use the stated denominators | `pass_accuracy_denominator` is `pass_attempts`. `shot_share_denominator` is `event_count` |
| 6 | A zero denominator is undefined | Blank in the CSV, `None` in memory. 0 rows store a zero accuracy when the pass count is 0. A zero numerator with a positive denominator remains 0 |
| 7 | No negative or impossible counts | 0 negative count fields. Subtype duels on player rows sum to `duel_count` |
| 8 | `playerId` 0 is not a player | 48,031 events, including 1 shot, 6 passes, and 18,115 duels, sit in the reconciliation and on no player row |
| 9 | Global totals match Phase 1B | 643,150 events. Shots 8,451. Passes 328,657. Accurate 271,280. Inaccurate 57,377. Duels 176,688. keyPass tags 2,283. Assist tags 617. Goal tags 2,007, of which 914 are on Shot, 1,019 on Save attempt, and 74 on Free Kick |
| 10 | Cohort totals match the prior audit | 39 players, 30 with on-pitch exposure, 9 without. On-pitch events 16,375, passes 6,450, accurate passes 5,027, duels 7,347, shots 587, assist tags 41, keyPass tags 84 |
| 11 | Zero-event appearances are retained | 32 confirmed on-pitch rows with `event_count` 0, including 2 cohort appearances |
| 12 | Unknown bench is not coded as unused | 34 uncertain rows. 0 of them marked unused. 0 of them have events. The two cohort players with an unknown row also have a confirmed appearance |
| 13 | Event-type tags are not double-counted | A synthetic pass with accurate, keyPass, and assist tags is one event. A Goal tag on a Save attempt does not increment `shot_events_with_goal_tag`. England keyPass tags by event type: Pass 1,749, Free Kick 467, Duel 58, Shot 7, Others on the ball 2. Assist tags: Pass 517, Free Kick 76, Duel 16, Shot 4, Others on the ball 4. Player rows have 1,018 of the 1,019 Save-attempt Goal tags. The remaining one is on `playerId` 0 |
| 14 | Outputs are reproducible from the original files | The script reads the local raw files and the Phase 2B function. It does not download, does not open the other leagues, and does not edit raw data. Processed files are gitignored |

## Exposure balance

| Class | Rows | Events |
|---|---:|---:|
| Confirmed on pitch | 10,443 | 595,037 |
| Confirmed unused | 3,191 | 82, on 7 rows |
| Uncertain | 34 | 0 |
| `playerId` 0, not a row | — | 48,031 |
| Sum | 13,668 rows | 643,150 |

The seven unused rows with events are match/team/player `(2499887, 1627, 434159)` 1, `(2499906, 1627, 8958)` 27, `(2499921, 1628, 8049)` 1, `(2499968, 1611, 3413)` 14, `(2500025, 1639, 3326)` 15, `(2500032, 1612, 25393)` 23, and `(2500095, 1625, 71654)` 1. Their event names are Pass 39, Duel 27, Others on the ball 10, Foul 3, Shot 2, and Offside 1.

## Coordinates

Player-attributed shots: 8,450 origins and 0 missing. That is 8,451 file shots minus the one `playerId` 0 shot. Player-attributed passes: 328,651 starts and 328,651 ends, 0 missing ends. That is 328,657 file passes minus 6 `playerId` 0 passes.

Duel subtypes on player rows: Air 34,788, Ground attacking 49,018, Ground defending 47,531, Ground loose ball 27,236, other 0. These sum to 158,573. Adding the 18,115 `playerId` 0 duels returns 176,688.

## What the tests do not prove

A passing test does not accept D029, does not confirm the official marking criteria, and does not make a ratio into a measure of player quality. `docs/assessment_briefs/` still has no official brief.
