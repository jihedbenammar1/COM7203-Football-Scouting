# Player feature engineering

**Date:** 10 November 2026
**Script:** `src/build_player_features.py`
**Inputs:** England matches, `players.json`, `events_England.json`, and `tags2name.csv`. The script calls `build_player_participation.build_rows` and does not re-decide who was on the pitch.
**Outputs:** gitignored files under `data/processed/`. Raw files are not modified.

## What was built

| Output | Grain | Rows |
|---|---|---:|
| `phase2c_player_match_features.csv` | Match, team, player | 13,668 |
| `phase2c_player_match_coordinates.jsonl` | Match, team, player, only where a shot or a pass was observed | 10,335 |
| `phase2c_player_season_features.csv` | Player, season | 603 |
| `phase2c_cohort_season_features.csv` | Provisional young forwards, one row each | 39 |
| `phase2c_feature_summary.json` | Reconciliation totals | 1 |

The 603 season rows are every player who appears in a lineup or on a bench. The cohort extract is the 39-player population, not a ranked shortlist.

## Rules that change the reading of a count

1. A confirmed on-pitch appearance with zero events stays in the match table with `event_count` 0. There are 32 such rows. Two of them belong to the provisional cohort, and those players still have events in another match.
2. A confirmed unused substitute is `confirmed_unused`. The absence of statistics is no on-pitch exposure. It is not a poor performance.
3. Seven unused-substitute rows still have events: 82 events in total (Pass 39, Duel 27, Others on the ball 10, Foul 3, Shot 2, Offside 1). None of the seven is in the provisional cohort. The counts stay on the match row and are excluded from season on-pitch sums. The script does not relabel them as appearances, because an event is not used to overturn the squad lists.
4. An unknown bench row stays `uncertain`. England has 34. None of them has an event. They are not forced to zero exposure and they are not called unused.
5. `minutes_played` is empty on every row. No per-90 rate is calculated.
6. `playerId` 0 has 48,031 events. Those events are in the league balance and on no player row. They include 1 shot, 6 passes, and 18,115 duels.
7. A Goal tag is stored with its event type. Shot events with that tag are a separate column, `shot_events_with_goal_tag`. Save attempts are not added to that column.
8. A keyPass or assist tag is stored with its event type. The tag does not create a second event.

## Season aggregation

Season counts sum confirmed on-pitch match rows only.

Confirmed on-pitch events are 595,037. That is 595,119 events attached to participation rows, minus the 82 events on unused rows. Unknown rows contribute 0. Adding the 48,031 `playerId` 0 events returns the file total of 643,150.

The cohort on-pitch sums match the Phase 1B group totals, because the 82 unused-row events are outside the cohort and the two unknown cohort rows have no events:

| Quantity | On-pitch cohort sum |
|---|---:|
| Events | 16,375 |
| Pass attempts | 6,450 |
| Accurate passes | 5,027 |
| Duels | 7,347 |
| Shots | 587 |
| Assist tags | 41 |
| keyPass tags | 84 |

All 39 cohort players remain. Thirty have at least one confirmed on-pitch appearance. Nine have none. Confirmed appearances among the 39 are 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 2, 3, 4, 4, 6, 6, 7, 8, 9, 11, 12, 13, 14, 15, 21, 21, 23, 28, 29, 30, 31, 32, 33, 35, and 38.

## Scientific limits

These limits are properties of the data. They are not removed by a clean reconciliation.

- **Exposure differs inside the same season.** One cohort player has a single confirmed appearance. Another has 38. A ratio from one appearance is an observed proportion, not a stable season rate.
- **Small samples.** Nine of the 30 on-pitch cohort players have fewer than five confirmed appearances. No cutoff was invented to drop them. The denominator is the warning.
- **Unused-only players.** The nine players with no confirmed appearance have undefined ratios. Leaving them out of a plot would describe the players who played. It would not describe the 39-player population.
- **Unknown participation.** Two cohort players each have one unknown bench row and also have confirmed appearances. Those unknown rows are reported and are not given a zero.
- **Mixed roles.** `Forward` is the source role name. The files have no sub-role, lineup position, or formation string, so a wide forward and a central forward are not separated.
- **Team and opponent.** `team_ids` records the clubs on the participation rows. One of the 39 cohort players has rows for more than one team. Opponent, game state, and the strength of the other team are not in these features. A count is not adjusted for either.
- **Event definitions.** Pass accuracy is the published tag partition, not a coaching grade. Duel counts are not duels won. Wyscout stores many duels as two events, so a duel count is not a count of unique contests. Shot maps use the first coordinate as the origin. The second shot coordinate is not treated as the end location.
- **Tags are not official totals.** The Goal tag also sits on Save attempt and Free Kick events. Assist and keyPass tags sit on more than one event type. No column is named goals, assists, or key passes as a single total.
- **One event is not one independent observation.** Events are nested in matches and players. These tables do not support a test that treats 643,150 events as independent cases.
- **No quality claim.** Nothing here ranks a player, weights a metric, or says that a higher count is a better signing.

Definitions and denominators are in [metrics_specification.md](metrics_specification.md). The checks are in [feature_validation.md](feature_validation.md).
