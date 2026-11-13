# Phase 3B profile comparison

**Date:** 13 November 2026
**Script:** `src/compare_appearance_profiles.py`
**Population:** the same 39 provisional young forwards. The age rule and the research question are unchanged.
**Output:** `data/processed/phase3b_profile_summary.json` (gitignored). Players in that file are ordered by player id.

A confirmed appearance is one on-pitch row: a start or a recorded substitute appearance. Unused and uncertain rows stay out of both profiles. An appearance is a row count. It is not a minute count, and this note does not calculate a per-90 rate.

Pass accuracy is the accurate-tag count divided by pass attempts. When the attempts are zero, the ratio stays blank. The same rule applies after a match is removed.

A change of 0.05 in that ratio is a five-percentage-point reporting threshold. A result is listed when one removed match moves the pooled ratio by at least five percentage points, or when fewer than two of the player's matches contain a pass. The threshold decides which cases this note lists. This comparison does not run a significance test.

## The two pools

| Profile | Players with a row | Appearances | Pass attempts | Accurate-tag passes | Pass accuracy | Events | Shots | Duels |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All confirmed appearances | 30 | 440 | 6,450 | 5,027 | 0.779380 | 16,375 | 587 | 7,347 |
| Starts only | 22 | 220 | 5,101 | 3,996 | 0.783376 | 12,824 | 458 | 5,717 |

The start rows are a subset of the 440. The other 220 confirmed appearances are substitute appearances: 1,349 pass attempts, 1,031 accurate-tag passes, 3,551 events, 129 shots, and 1,630 duels. Those two blocks add back to the all-confirmed pool.

Eight of the 30 players appear only as substitutes. Nine players still have no confirmed appearance. Together with the 22 who start at least once, that is the full cohort of 39.

The two pooled ratios differ by 0.003996. On these denominators, 6,450 attempts against 5,101, the cohort pools sit on the same side of the 0.05 label. The player-level comparison is where the profiles separate.

Both ratios are defined for all 22 players who have a start. One of those 22 crosses the label.

## Where the two profiles separate

Sandro (player 5911) has 8 confirmed appearances, of which 3 are starts.

| Profile | Appearances | Accurate-tag passes | Pass attempts | Pass accuracy |
|---|---:|---:|---:|---:|
| All confirmed | 8 | 60 | 80 | 0.750000 |
| Starts only | 3 | 30 | 44 | 0.681818 |

The absolute difference is 0.068182. The five substitute appearances account for the other 30 accurate-tag passes out of 36 attempts. No other player in the 22 has an absolute difference of 0.05 or more. The next four differences, still below the label, are M. Batshuayi 0.036302 (12 appearances, 64/82 against 3 starts, 32/43), K. Iheanacho 0.032125 (21 appearances, 189/233 against 7 starts, 113/134), G. N'Koudou 0.029525 (9 appearances, 65/82 against 2 starts, 29/38), and J. Locadia 0.025397 (6 appearances, 31/45 against 3 starts, 25/35).

The eight players with confirmed appearances and no start have a blank starts-only ratio because the start denominator is zero.

| Player | Player id | Substitute appearances | Accurate-tag passes | Pass attempts | All-confirmed accuracy |
|---|---:|---:|---:|---:|---:|
| A. Mitrović | 128214 | 6 | 37 | 48 | 0.770833 |
| D. Origi | 134708 | 1 | 1 | 1 | 1.000000 |
| J. Sinclair | 234408 | 4 | 6 | 7 | 0.857143 |
| V. Janssen | 269676 | 1 | 0 | 0 | blank |
| E. Nketiah | 346158 | 3 | 6 | 7 | 0.857143 |
| L. Nmecha | 353241 | 2 | 4 | 4 | 1.000000 |
| J. Ngoy | 448038 | 1 | 4 | 5 | 0.800000 |
| L. Lumeka | 531655 | 1 | 7 | 11 | 0.636364 |

## Leave-one-out on all confirmed appearances

Each player's pooled ratio was recalculated once for every confirmed appearance removed. The evidence labels on the 39 players are:

| Evidence | Players | Rule |
|---|---:|---|
| One match moves the ratio by at least 0.05 | 5 | At least two matches contain a pass, and the largest absolute change reaches the label |
| Too little evidence | 4 | Passes exist, and fewer than two matches contain a pass |
| Undefined | 10 | Pass attempts are zero |
| Largest one-match change stays under 0.05 | 20 | At least two matches contain a pass |

The ten undefined ratios are V. Janssen (1 appearance, 0 passes) and the nine players with no confirmed appearance.

### One match moves the pooled ratio

| Player | Player id | Appearances (starts) | Full ratio | Match removed | Removed attempts (accurate) | Remaining attempts (accurate) | Remaining ratio | Absolute change |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sandro | 5911 | 8 (3) | 60/80 = 0.750000 | 2499723, start | 19 (11) | 61 (49) | 0.803279 | 0.053279 |
| A. Sørloth | 55224 | 4 (4) | 53/85 = 0.623529 | 2499993, start | 17 (7) | 68 (46) | 0.676471 | 0.052941 |
| J. Sinclair | 234408 | 4 (0) | 6/7 = 0.857143 | 2499934, substitute | 1 (0) | 6 (6) | 1.000000 | 0.142857 |
| G. N'Koudou | 270828 | 9 (2) | 65/82 = 0.792683 | 2500038, start | 31 (22) | 51 (43) | 0.843137 | 0.050454 |
| E. Nketiah | 346158 | 3 (0) | 6/7 = 0.857143 | 2500022, substitute | 4 (3) | 3 (3) | 1.000000 | 0.142857 |

Sinclair and Nketiah move by 0.142857 because the removed match is one pass, or four passes, out of seven. N'Koudou has nine appearances and eight matches with a pass; the match that moves his ratio contains 31 of his 82 attempts. Sørloth's four appearances are all starts, so his two profiles are the same ratio.

Two players sit just under the label. J. Locadia has 6 appearances and 31/45. Removing substitute appearance 2500012, which has 0 accurate passes out of 3 attempts, leaves 31/42 and a change of 0.049206. A. Mitrović has 6 substitute appearances and 37/48. Removing substitute appearance 2499854, 11 accurate passes out of 12 attempts, leaves 26/36 and a change of 0.048611. Both stay in the group of 20.

### Too little evidence to compare

These four players have passes, and only one match contains them. Removing that match leaves a zero denominator, so the leave-one-out change stays blank.

| Player | Player id | Appearances | Starts | Accurate-tag passes | Pass attempts | Pass accuracy |
|---|---:|---:|---:|---:|---:|---:|
| D. Origi | 134708 | 1 | 0 | 1 | 1 | 1.000000 |
| J. Boga | 227756 | 1 | 1 | 4 | 4 | 1.000000 |
| J. Ngoy | 448038 | 1 | 0 | 4 | 5 | 0.800000 |
| L. Lumeka | 531655 | 1 | 0 | 7 | 11 | 0.636364 |

## Leave-one-out on starts only

The same check on start rows gives 15 players under the label, 6 players moved by one start, 1 player with too little evidence, and 17 undefined start ratios. The 17 are the 9 players with no confirmed appearance and the 8 who never start. J. Boga is the one starts-only case with too little evidence: 1 start and 4/4.

Three players whose all-confirmed ratio stays under the label are moved once the substitute appearances are left out. Each has three or four starts.

| Player | All-confirmed ratio | Starts | Start ratio | Start removed | Removed attempts (accurate) | Remaining attempts (accurate) | Remaining ratio | Absolute change |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S. Berahino | 65/86 = 0.755814 on 15 appearances | 3 | 27/36 = 0.750000 | 2499920 | 15 (13) | 21 (14) | 0.666667 | 0.083333 |
| M. Batshuayi | 64/82 = 0.780488 on 12 appearances | 3 | 32/43 = 0.744186 | 2499950 | 23 (16) | 20 (16) | 0.800000 | 0.055814 |
| I. Brown | 88/118 = 0.745763 on 13 appearances | 4 | 63/84 = 0.750000 | 2499871 | 28 (18) | 56 (45) | 0.803571 | 0.053571 |

Sandro, A. Sørloth, and G. N'Koudou also move on the starts-only check. Sandro's largest start deletion is match 2499740: 3 starts, 30/44, and removing 11/12 leaves 19/32, a change of 0.088068. Sørloth is unchanged from the table above. N'Koudou has 2 starts and 29/38. Removing start 2500038, 22/31, leaves the other start at 7/7, a change of 0.236842.

## What these comparisons support

The all-confirmed pool and the starts-only pool are close: 5,027/6,450 against 3,996/5,101, on 440 and 220 appearances. Restricting the profile to starts removes half of the confirmed rows and 1,349 of the 6,450 passes, and the pooled ratio moves by 0.003996.

At player level the same restriction is a different comparison. Twenty-two players have both ratios. Sandro is the one whose ratios differ by at least 0.05, and his start denominator is 44 passes across 3 starts. Five players have an all-confirmed ratio that one match can move by at least 0.05, and four players have only one match with a pass. Those nine results need the appearance count and the pass count beside them. A larger appearance count does not by itself make the ratio stable: N'Koudou has 9 appearances, and one of them contains 31 of his 82 passes.
