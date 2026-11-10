# Metrics specification

**Date:** 10 November 2026
**Status:** Definitions used by `src/build_player_features.py`. These are observed counts and ratios. They are not ability scores.
**Appearance source:** the Phase 2B participation table. Decision D029 remains Provisional. This specification does not treat that review as accepted.

A blank ratio in the CSV is Python `None`. It means the denominator is zero. It is not a measured zero.

## Player-match counts

One row is one match, one team, and one player from the participation table. `playerId` 0 is not a row.

| Feature | Source | Formula | Unit | Denominator | Missing data | What it does not mean |
|---|---|---|---|---|---|---|
| `event_count` | Events with that match, team, and player | Count of events | events | None | A confirmed appearance with no events stays, with count 0 | Not minutes, and not a quality score |
| `shot_count` | `eventName == Shot` | Count | events | None | Zero is a count, including on a confirmed appearance | Not expected goals and not goals |
| `pass_attempts` | `eventName == Pass` | Count | events | None | Zero stays zero | Not a pass rating |
| `accurate_passes` | Pass and the tag labelled `accurate` (id 1801) | Count | events | None | A pass with both accuracy tags, or neither, is counted in `pass_attempts` and in neither accuracy column, and the row is flagged | Not "good" in a coaching sense |
| `inaccurate_passes` | Pass and the tag labelled `not accurate` (id 1802) | Count | events | None | Same partition rule as accurate passes | Not a turnover model |
| `duel_air`, `duel_ground_attacking`, `duel_ground_defending`, `duel_ground_loose` | `eventName == Duel` and the published `subEventName` | Count of that subtype | events | None | Any other subtype would increment `duel_other_subtype`. England has none on player rows | Not duels won |
| `duel_count` | All duel events on the row | Sum of the subtype columns | events | None | `playerId` 0 duels are excluded here and kept in the league reconciliation | Not a defensive rating |
| `keypass_tag_count` | Tag labelled `keyPass` (id 302), any event name | Count of tags | tags | None | Also stored by event name in `keypass_by_event_type` | Not a single key-pass skill total |
| `assist_tag_count` | Tag labelled `assist` (id 301), any event name | Count of tags | tags | None | Also stored by event name in `assist_by_event_type` | The tag map does not define the assist rule. Not a conventional assist total |
| `shot_events_with_goal_tag` | Shot events that also have the tag labelled `Goal` (id 101) | Count | shot events | None | A Goal tag on a Save attempt or a Free Kick is not added here | Not a goals column |
| `goal_tag_count` | Every event with the Goal tag | Count of tags | tags | None | Split by event name in `goal_tag_by_event_type` | Not goals scored |

## Player-match ratios

| Feature | Formula | Denominator column | Zero denominator | Reading |
|---|---|---|---|---|
| `pass_accuracy` | `accurate_passes / pass_attempts` | `pass_accuracy_denominator` | Blank, not 0 | Share of this row's passes carrying the accurate tag |
| `shot_share_of_events` | `shot_count / event_count` | `shot_share_denominator` | Blank, not 0 | Share of this row's events that are shots. Involvement, not finishing skill |

No duel-subtype share is stored. The subtype counts and `duel_count` are the numerator and the denominator if that share is calculated later. A player with no duels has an undefined share.

## Coordinates

| Feature | Rule | Unit | Missing data |
|---|---|---|---|
| Shot origin | First `positions` point of a Shot. The second point is not used. | Count in the CSV. Coordinates in the JSONL | `shot_origin_missing` counts a shot with no numeric first point. England player shots have none missing |
| Pass start | First `positions` point of a Pass | Count in the CSV. Coordinates in the JSONL | A pass with no numeric first point is absent from `pass_start_count` |
| Pass end | Second `positions` point of a Pass | Count in the CSV. Coordinates in the JSONL | `pass_end_missing` counts a pass with no numeric second point. England player passes have none missing |

Coordinates stay on the source 0–100 scale. They are not converted to metres and not turned into expected goals.

## Exposure fields copied or derived from Phase 2B

| Feature | Rule |
|---|---|
| `participation_status` | Unchanged from Phase 2B |
| `exposure_class` | `started` and `substitute_on` become `confirmed_on_pitch`. `unused_substitute` becomes `confirmed_unused`. Any other status, including `unknown_bench`, becomes `uncertain` |
| `performance_comparable` | True only for `confirmed_on_pitch`. This means the row enters the on-pitch sums. It does not mean the sample is large enough for a stable ratio |
| `minutes_played` | Always empty |
| Per-90 | Not calculated. No column |

An unused row that nevertheless has events keeps the observed counts on that match row, receives `unused_row_has_events`, and does not enter season on-pitch sums. An unknown row with events is flagged `unknown_row_has_events` and is also left out of those sums. Neither case is coded as poor performance.

## Player-season features

One row per player and season. Counts and coordinate counts sum **confirmed on-pitch match rows only**. Unused and unknown match counts are not added.

| Feature | Formula | Zero denominator |
|---|---|---|
| `confirmed_on_pitch_appearances` | Count of confirmed on-pitch match rows | Not a ratio |
| `zero_event_confirmed_appearances` | Those rows whose `event_count` is 0 | Not deleted |
| `unknown_participation_rows` | Count of uncertain match rows | Not recoded as unused |
| `unused_substitute_rows` | Count of confirmed unused match rows | Not treated as minutes of zero |
| `pass_accuracy` | Sum of on-pitch accurate passes divided by the sum of on-pitch pass attempts | Blank when the player has no on-pitch pass |
| `shot_share_of_events` | Sum of on-pitch shots divided by the sum of on-pitch events | Blank when the player has no on-pitch event |
| `no_on_pitch_exposure` | True when `confirmed_on_pitch_appearances` is 0 | The nine unused-only cohort players stay in the cohort file with blank ratios |

`team_ids` lists every team on any participation row, including unused and unknown rows. `team_count` is the number of distinct teams. It is context, not a quality weight.

No appearance cutoff is applied and none is stored as a flag. The appearance count is the evidence that a ratio may be unstable.

## Cohort file

`phase2c_cohort_season_features.csv` keeps every provisional young forward: role `Forward` and completed age 18–23 on 1 August 2017. Players with no on-pitch exposure remain in the file. The age rule is still D014 Provisional.
