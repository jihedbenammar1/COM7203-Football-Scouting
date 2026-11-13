# Exploratory analysis

**Date:** 10 November 2026
**Script:** `src/exploratory_analysis.py`
**Population:** the 39 provisional young forwards. The age rule and the research question are still proposals. This note does not accept them.
**Figures:** `visuals/`. Matplotlib 3.11.2.

The unit of the results below is the player, or the player-match. It is not the event. The 16,375 on-pitch cohort events are nested in 440 confirmed appearances and in 30 players.

## Population

The cohort has 597 player-match rows: 440 confirmed on pitch, 155 confirmed unused, and 2 uncertain. The two uncertain rows belong to two players who also have a confirmed appearance, and those rows have no events.

| Group | Players |
|---|---:|
| Provisional cohort | 39 |
| At least one confirmed on-pitch appearance | 30 |
| No confirmed on-pitch appearance | 9 |
| Confirmed appearances | 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 2, 3, 4, 4, 6, 6, 7, 8, 9, 11, 12, 13, 14, 15, 21, 21, 23, 28, 29, 30, 31, 32, 33, 35, 38 |

One cohort player has participation rows for more than one team. Two confirmed appearances, both in the cohort, have zero events. V. Janssen has one confirmed appearance and no pass, so his pass-tag ratio is blank. The other nine blank ratios are the players with no confirmed appearance.

On-pitch cohort totals, unchanged from Phase 2C: 16,375 events, 6,450 passes, 5,027 accurate-tag passes, 7,347 duels, 587 shots.

## What the distributions show

Among the 30 players with a confirmed appearance, the median event count is 253. The nearest-rank 25th and 75th percentiles are 24 and 539. The median shot count is 6.5. The median accurate-pass tag ratio, among the 29 players with at least one pass, is 0.780.

Shot totals move with appearances. The descriptive Spearman rank correlation between confirmed appearances and shot events is 0.938 on these 30 players. The same correlation with all on-pitch events is 0.955. A raw shot total in this cohort is largely an exposure total. The rank correlation between pass attempts and the accurate-tag ratio is -0.266 on the 29 players with a pass. More passes are not accompanied by a higher tag ratio here. That is a description of these 29 points, not a general law.

Within a player, match event counts also move. The median gap between that player's busiest and quietest confirmed appearance is 49 events. A player with one appearance has a gap of zero, and that zero is included in the median.

Duel events on the confirmed appearances: Ground attacking 3,253, Air 1,790, Ground loose ball 1,262, Ground defending 1,042. The sum is 7,347. The attacking subtype is the largest. It is the published subtype, not a count of duels won, and Wyscout often stores both sides of a duel (Decroos et al., 2019).

## Locations

All 587 cohort shot origins have source x of at least 50. The median x is 89. Across all player rows in the league, the median shot-origin x is 87. That supports the published orientation: x = 100 is the attacking direction (Pappalardo et al., 2019). The plotted point is the first coordinate. It is not where the shot ended, and it is not an expected-goals location.

The 6,450 cohort pass starts have median x 69. They cover both halves and are denser toward the attacking end. End points are stored and are not drawn. The figure is not a pass-success map.

## Exposure and the labelled screens

Shots per confirmed appearance is a descriptive ratio. It is blank when appearances are zero. It is not a per-90 rate, because a confirmed appearance is not 90 minutes. The median of that ratio is 0.75 among the 30, 1.10 among the 21 with at least five appearances, and 1.49 among the 12 with at least fifteen. The screen changes the ratio as well as the totals. The cause is not identified: players who appear more often may also be the players asked to shoot, or they may play in different teams.

| Minimum confirmed appearances | Players kept | Players left out | Share of the 39 | On-pitch events kept | Shots kept | Median pass-tag ratio | Players with a blank ratio |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0, the full cohort | 39 | 0 | 1.00 | 16,375 | 587 | 0.780 | 10 |
| 1 | 30 | 9 | 0.77 | 16,375 | 587 | 0.780 | 1 |
| 5 | 21 | 18 | 0.54 | 16,022 | 580 | 0.771 | 0 |
| 15 | 12 | 27 | 0.31 | 13,912 | 528 | 0.764 | 0 |

None of these cuts is a valid sample-size rule. The cut at 5 drops 18 players and only 353 events. The cut at 15 drops 27 players and keeps 85 percent of the events. A figure built only on the 12 would describe the players who appeared most often. It would no longer describe the 39.

The pass-tag ratio moves only from 0.780 to 0.764 across these screens. The counts move much more. In this cohort the ratio is less sensitive to the screen than the shot total is.

## Match-level ratio spread

For 18 players with at least eight confirmed appearances and at least two matches that contain a pass, the season ratio sits inside a wide match range. Several of the extreme match ratios have a very small denominator. L. Mousset's season ratio is 0.633 on 169 passes, while his lowest and highest match ratios are 0 on 1 pass and 1 on 1 pass. Gabriel Jesus, T. Abraham, M. Rashford, and Richarlison each have a match ratio of 0 on a single pass, beside season ratios from 0.696 to 0.832. R. Sterling's narrowest low match is 0.690 on 29 passes, against a season ratio of 0.855 on 1,174 passes. The line on the figure is the range of observed match ratios. It is not a confidence interval.

## Figures

Each file carries its title, axis units, caption, and the Pappalardo et al. (2019) source line.

| File | What it shows |
|---|---|
| `visuals/cohort_participation.png` | 9 players with no confirmed appearance and 30 with at least one |
| `visuals/appearance_distribution.png` | The 39 appearance counts, including the nine zeros |
| `visuals/shots_against_appearances.png` | Shot events against appearances for the 30 |
| `visuals/passes_against_accuracy.png` | Pass attempts against the tag ratio for the 29 with a pass |
| `visuals/duel_composition.png` | Subtype counts, ordered by appearances, for players with a duel |
| `visuals/shot_origins.png` | 587 shot origins on the 0–100 scale |
| `visuals/pass_starts.png` | 6,450 pass starts on the same scale |
| `visuals/exposure_band_counts.png` | Shot, pass, and duel counts for the eight players with at least 28 appearances |
| `visuals/pass_accuracy_match_range.png` | Season ratio and match range for 18 players |

The eight-player figure is an exposure screen so that the counts being compared come from players with a similar number of appearances. The order is appearances, then player id. It is not a shortlist and not a ranking. Inside that band the counts still diverge: Richarlison has 90 shots and 1,215 duels in 38 appearances; T. Abraham has 39 shots and 241 passes in 31 appearances; R. Sterling has 1,174 passes in 33 appearances. Minutes inside those appearances are unknown, so the divergence is not a per-90 difference.

Display names decode literal backslash-u sequences that `players.json` stores as text. The raw file was not edited. Player id remains the key.

## What this analysis does not show

It does not show who is the better forward, who should be signed, or who will improve. It does not separate central and wide forwards. It does not adjust for opponent or team strength. It does not turn the Goal tag into goals. The 82 quarantined events are documented in [participation_event_conflicts.md](participation_event_conflicts.md) and are not in these cohort totals.
