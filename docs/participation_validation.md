# Participation validation

**Date:** 10 November 2026
**Script:** `src/build_player_participation.py`
**Tests:** `tests/test_player_participation.py`
**Outputs:** `data/processed/phase2b_player_match_participation.csv` and `data/processed/phase2b_participation_summary.json` (gitignored)

Participation is defined from England match metadata only. Event counts are attached after the status is set. A player with no events can still be on the pitch.

## What was built

One row for every player who appears in a starting lineup or on a bench in `matches_England.json`. The table is built for the whole competition before the young-forward flag is applied. No other league is read. Raw files are not edited.

| Check | Result |
|---|---:|
| Rows | 13,668 |
| Duplicate match-team-player keys | 0 |
| Matches | 380 |
| Competition id | 364 on every row |
| Season id | 181150 on every row |
| Starting lineup memberships | 8,360 (760 team-matches × 11) |
| Bench memberships | 5,308 |
| Started | 8,360 |
| Substitute on | 2,083 |
| Unused substitute | 3,191 |
| Unknown bench | 34 |
| Minutes played populated | 0 |

8,360 + 2,083 + 3,191 + 34 = 13,668. Bench memberships equal substitute-on plus unused plus unknown bench (2,083 + 3,191 + 34 = 5,308). No player had to be added from the event file. No row was given a contradictory status.

## Anomalies kept from Phase 1A

These counts were recalculated. They were not forced.

| Anomaly | Result |
|---|---|
| Substitution rows | 2,083, all with an integer minute |
| Minute greater than 90 | 56 substitution rows. Both the player leaving and the player entering are flagged, so the player-row flag count is 112. |
| Substitution list stored as the string `null` | 5 team-matches: match 2500039 team 1628, 2499990 team 1609, 2499992 team 1646, 2499980 team 1628, 2499941 team 1628 |
| Chained substitution | 3 team-matches, one middle player each: 2499747 team 1644, 2499739 team 1659, 2499721 team 1610 |
| Non-zero lineup `redCards` and not substituted off | 37 |
| Non-zero `redCards` stored on a bench row | 2 |
| Bench player id missing from `players.json` | 5 rows |

On a `null` substitution list the 11 starters stay confirmed on the pitch, with exit unknown. The bench players on those five team-matches are `unknown_bench` (34 rows), not unused substitutes.

## Events

| Check | Result |
|---|---:|
| Events in `events_England.json` | 643,150 |
| Attached to a participation row | 595,119 |
| `playerId` 0, not attributed to a player | 48,031 |
| Events with no participation row | 0 |
| Sum | 643,150 |

32 confirmed on-pitch rows have zero events. All 32 are substitutes who came on. Fourteen of those entries are after minute 90. None of the 32 is reclassified as unused. Two of the 32 rows belong to the provisional young-forward cohort. Those two players still have events in at least one other match, so the seasonal statement "30 players have at least one event" still holds.

## Provisional cohort

The Phase 1A rule is unchanged: squad appearance, role `Forward`, completed age 18–23 on 1 August 2017.

| Seasonal result | Players |
|---|---:|
| Cohort | 39 |
| At least one confirmed on-pitch row | 30 |
| Unused substitute in every squad row | 9 |
| Not resolved to those two groups | 0 |
| On-pitch players with no events in any match | 0 |
| Unused-only players with an event | 0 |

The cohort has 597 player-match rows. Two of those rows are confirmed substitute appearances with zero events. Two further rows are `unknown_bench`. Both of those players also have a confirmed on-pitch appearance in another match, so they stay in the seasonal group of 30. The nine bench-only players are not on a `null` substitution list.

## What this does not show

No row contains minutes played. No per-90 value is calculated. A substitution minute is the stored integer, including the 56 rows after minute 90. A non-zero `redCards` value is the stored card field. It is not used as an exit minute. The final whistle is not in the file.
