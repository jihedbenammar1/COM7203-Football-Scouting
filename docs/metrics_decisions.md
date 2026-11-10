# Metric decisions

**Date:** 10 November 2026  
**Status:** Working rules for a later player table. No player values are computed here.  
**Source of the counts:** Phase 1B England audit. League totals below are audit results, not new calculations.

## Use

| Metric | Rule | Unit | League total already audited | Player table later? |
|---|---|---|---|---|
| Shot | `eventName` is Shot | events | 8,451 | Yes, for the 30 on-pitch forwards |
| Pass | `eventName` is Pass | events | 328,657 | Yes |
| Accurate pass | Pass plus tag 1801 | events | 271,280 | Yes |
| Pass not accurate | Pass plus tag 1802 | events | 57,377 | Yes, as the complement |
| Accurate-pass ratio | Accurate passes divided by that player's passes | ratio, with the pass count printed beside it | Not a league ratio for players | Yes, only with the denominator |
| Duel | `eventName` is Duel, and `playerId` is not 0 | events | 176,688 duels in the file, of which 18,115 have `playerId` 0 | Yes, after dropping player 0 |
| Duel subtype share | One published subtype divided by that player's duels | ratio, with the duel count printed beside it | Subtypes sum to 176,688 | Yes, as composition, not as duels won |
| Shot share of events | Shot events divided by that player's events | ratio, with the event count printed beside it | Not computed per player | Yes, as involvement, not as finishing skill |
| Matches with an event | Distinct `matchId` among that player's events | matches | All 380 matches have events | Yes, as exposure context |
| Shot origin map | `positions` of Shot events, attacking-team 0–100 scale | location | Coordinates are inside 0–100 | Yes, as a plot, not as expected goals |
| Pass map | Start and end `positions` of Pass events | location | Passes have the coordinate checks of all events | Yes, aggregated or filtered so the plot stays readable |

Every pass in the England file has exactly one of tag 1801 or tag 1802. That partition is a data check. It is not a claim that the tag matches a coach's definition of a good pass.

## Report only with the event type

| Tag | id | Why it is not a single total |
|---|---:|---|
| Goal | 101 | 2,007 tags: 914 on Shot, 1,019 on Save attempt, 74 on Free Kick |
| keyPass | 302 | 2,283 tags: 1,749 on Pass, and the rest on other event names |
| assist | 301 | 617 tags: 517 on Pass, and the rest on other event names. The map names the tag and does not define the rule. |

A later table may count "Shot events that also have the Goal tag" if the column name says that. It may not title the column Goals.

## Do not calculate

- Per-90 rates, or any rate that divides by an assumed 90 minutes
- Exact minutes played
- Expected goals
- Market value or a fee
- A duel-won percentage. The tag map contains won and lost labels. Phase 1B did not apply them, and this design does not add that rule.
- A weighted score, a rank, or a z-score leaderboard
- PlayeRank and VAEP
- Own goals from the lineup `ownGoals` field. The own-goal tag appears 29 times in England events. That frequency is not adopted as an official own-goal total.

## Ratios and small counts

A ratio is allowed because its denominator is another event count, not a minute. It is still misleading when the denominator is small. The player table, when it is built, should show the count and the ratio together. Players below a cut will be marked, not deleted, until you choose the cut.

The nine bench-only forwards have zero events. They are not given a ratio of zero. They are reported as no on-pitch events.

## Participation is not playing time

Started, substitute, and bench-only come from the squad lists. A substitution minute is an integer in the match file, not seconds played. Card minutes match card tags and are not an exit time for a minutes model. None of these fields becomes the denominator of a rate in this design.
