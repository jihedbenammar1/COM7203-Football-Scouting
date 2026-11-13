# Statistical limitations

**Date:** 10 November 2026
**Applies to:** the Phase 3A description in `docs/exploratory_analysis.md`
**Status:** Limits of that description. Not a claim that the description is an accepted result.

## The sample is not 643,150

England has 643,150 events in 380 matches. The cohort description uses 39 players and, inside that, 440 confirmed on-pitch player-matches. Events from the same player and the same match are dependent. O'Donoghue et al. (2012) is available here only as an abstract, and that abstract is enough for the caution already recorded: a difference that appears at event level can disappear when the match is the unit. This phase does not run a significance test on events.

The Spearman figures are rank descriptions of 30 or 29 players. They have no sampling interval. A value of 0.938 between appearances and shots says the order of shot totals is close to the order of appearances in this season. It does not estimate a correlation for other seasons or other leagues.

## Exposure is unequal and minutes are missing

Confirmed appearances run from 0 to 38. A confirmed appearance can be a start or a short substitute spell. Exact minutes cannot be rebuilt from this file (D021, D030). Shots per confirmed appearance still treats those spells as the same unit. That is why the report refuses the name "per-90" and refuses to read the ratio as ability.

The nearest-rank 25th and 75th percentiles of on-pitch events among the 30 are 24 and 539. Any comparison of totals that hides the appearance count compares exposure first.

## Ratios are unstable where the denominator is small

A zero pass count produces a blank ratio, not zero. Ten cohort players have a blank ratio: nine with no confirmed appearance, and V. Janssen with one appearance and no pass.

Where a season ratio is defined, the match ratios underneath it can be 0 or 1 because a match can contain one pass. L. Mousset, Gabriel Jesus, T. Abraham, M. Rashford, and Richarlison each have a match ratio of 0 on one pass. A binomial interval would treat passes as independent trials and would look narrower than the match range. It is not reported, because that independence is not available. The plotted range is the observed minimum and maximum match ratio.

Mackenzie and Cushion (2013) found that most of the technical performance-analysis papers they reviewed used small match samples. The relevant warning here is the same kind of warning, not a claim that their review measured this cohort: several forwards in the 39 have fewer than five confirmed appearances, and a ratio from those appearances is a description of a short run.

## Screens change who is described

The cuts at 1, 5, and 15 confirmed appearances are labels for a sensitivity check. They are not a rule for who is eligible. The cut at 5 keeps 21 of 39 players and 16,022 of 16,375 events. The cut at 15 keeps 12 players and 13,912 events. Event coverage stays high while player coverage falls. A result quoted from the 12 players is a result about the players who appeared most often.

## Event definitions

Pass accuracy is the share of passes carrying the published accurate tag. Every England pass has one of the two accuracy tags. The tag is not a coaching grade.

Duel counts are event counts. Decroos et al. (2019) state that Wyscout records a duel between two players as two events. A player's duel total is not the number of unique contests and is not duels won. `playerId` 0 duels are excluded from player rows and kept in the league reconciliation.

Shot maps use the first coordinate. The data paper's coordinate system is 0–100 from the attacking team's perspective. The league median shot-origin x of 87 agrees with that orientation. The second shot coordinate is not treated as the end location.

The Goal, assist, and keyPass tags stay split by event type. They are not totals of goals, assists, or key passes.

The source role `Forward` mixes roles. Average event location is not used as a role cluster, and it would not identify a central striker. The PlayeRank paper is a ranking method. It is not applied.

## The 82-event conflict

Seven unused-substitute rows carry 82 events. Each case is written up in `docs/participation_event_conflicts.md`. The status was not changed, because the substitution list and the event ids disagree and neither side is independently confirmed. Those events are out of the cohort totals already, because none of the seven is in the provisional cohort. Quarantine is a limit on the league-wide event table. It is not a fix.

## What would overclaim

A ranking, a weighted score, a per-90 leaderboard, a causal statement, a prediction of potential, and a transfer value are not supported by this file. Altmann et al. (2023) measured effective playing time with tracking data in another league. Their minutes are not a substitute for the missing minutes here. One historical men's season in one competition is the frame of every number above.
