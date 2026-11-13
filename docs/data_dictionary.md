# Data dictionary

**Status:** Phase 1B. Metadata fields were read in Phase 1A. The event section now records the England event file.  
**Audit:** `docs/data_audit.md`  
**Code:** `src/audit_wyscout.py`

Types are the JSON types in the files. A string that looks like a number is still a string. Empty strings and the string `"null"` are not JSON null.

The Scientific Data paper (Pappalardo et al., 2019, https://doi.org/10.1038/s41597-019-0247-7) describes these datasets. Names that differ between the paper and the file are listed after each table. The paper also points to Wyscout API documentation at https://apidocs.wyscout.com/. That documentation was not opened for this audit, so it is not used here as a field definition.

## competitions.json

Seven objects. One per competition.

| Field | Type seen | Notes |
|---|---|---|
| `name` | string | Examples: `English first division`, `European Championship`, `World Cup`. Years are not in the name. |
| `wyId` | integer | Competition id used by matches as `competitionId`. England is 364. |
| `format` | string | `Domestic league` or `International cup`. |
| `type` | string | `club` or `international`. |
| `area` | object | `name`, `id`, `alpha3code`, `alpha2code`. |
| `area.id` | string or integer | String on the five domestic leagues, including England `"0"`. Integer `0` on the European Championship and the World Cup. |
| `area.alpha2code` | string | Empty for England, the European Championship, and the World Cup. |
| `area.alpha3code` | string | England is `XEN`, not a standard ISO alpha-3 code. |

## teams.json

142 objects. `wyId` is unique.

| Field | Type seen | Notes |
|---|---|---|
| `wyId` | integer | Used as `teamId` in matches. |
| `name` | string | Common name. |
| `officialName` | string | |
| `city` | string | |
| `type` | string | `club` (98) or `national` (44). |
| `area` | object | Same area shape as competitions. |

## players.json

3,603 objects. `wyId` is unique. The paper's narrative figure of about 4,299 players is not the count of this file.

| Field | Type seen | Notes |
|---|---|---|
| `wyId` | integer | Player id used in lineups, benches, and substitutions. |
| `firstName`, `lastName`, `shortName` | string | The paper says `shortName2`. The file says `shortName`. Some names are stored as literal backslash-u text. Figures decode that text for labels. The file is not edited. |
| `middleName` | string | Empty on every row. |
| `birthDate` | string | `YYYY-MM-DD` on every row. Range 1973-01-15 to 2002-10-15. |
| `birthArea`, `passportArea` | object | Area object. |
| `role` | object | `name`, `code2`, `code3` only. No sub-role. |
| `role.name` | string | `Goalkeeper`, `Defender`, `Midfielder`, or `Forward`. |
| `foot` | string | `right`, `left`, `both`, empty, or the string `null`. |
| `height`, `weight` | integer | Centimetres and kilograms in the paper. Zero occurs (77 heights, 93 weights) and should not be treated as a measurement without a rule. |
| `currentTeamId` | integer, JSON null, or the string `null` | Point-in-time club, not a verified 2017/18 club. Integer 3,468; JSON null 91; string `null` 44. |
| `currentNationalTeamId` | integer or the string `null` | Integer 1,357; string `null` 2,246. |

Role codes that occur, with no mismatches:

| name | code2 | code3 |
|---|---|---|
| Goalkeeper | GK | GKP |
| Defender | DF | DEF |
| Midfielder | MD | MID |
| Forward | FW | FWD |

## matches.zip

One published zip. Seven JSON members, each a list of match objects. Member names and record counts are in `docs/data_audit.md`. Each member contains one `competitionId`. The 1,941 match `wyId` values are unique across the whole zip, not only inside each member.

### Match object

Observed on England matches, and the same key set is what the audit read there. Other competitions were profiled for ids, dates, status, and duration, not for every nested key.

| Field | Type seen in England | Notes |
|---|---|---|
| `wyId` | integer | Match id. |
| `competitionId` | integer | Joins to `competitions.wyId`. England 364. |
| `seasonId` | integer | England 181150 on all 380 rows. The season label `2017/18` is not a field. It is inferred from the `dateutc` range. |
| `gameweek` | integer | England 1–38, none missing. |
| `roundId` | integer | The paper's text says `roundID`. |
| `date` | string | Display timestamp with a GMT offset. |
| `dateutc` | string | `YYYY-MM-DD hh:mm:ss`. Parsed for all 1,941 matches. |
| `duration` | string | England: `Regular` only. Elsewhere also `ExtraTime` and `Penalties`. The paper text spells the third value `Penalities`. |
| `status` | string | `Played` on every match in the zip. |
| `label` | string | Club names and the score line. |
| `venue` | string | |
| `winner` | integer | Team `wyId`, or 0. On two England matches this is 0 while `score` and `label` show a home win. |
| `referees` | list | Length 4, 3, or 0 in England. Referee objects were not profiled. |
| `teamsData` | object | Two keys, each the team id as a string. |

### Team block inside `teamsData`

| Field | Type seen | Notes |
|---|---|---|
| `teamId` | integer | Joins to `teams.wyId`. |
| `side` | string | `home` or `away`. |
| `coachId` | integer | Not joined. Coaches file not downloaded. |
| `hasFormation` | integer | 1 on every England team block. |
| `score`, `scoreHT`, `scoreET`, `scoreP` | integer | The paper says `score` excludes penalties, `scoreET` includes extra time, and `scoreP` is after penalties. England extra-time and penalty scores were not used, because every England `duration` is `Regular`. |
| `formation` | object | Keys `lineup`, `bench`, `substitutions` only. No formation string. |

### Lineup row and bench row

| Field | Type seen | Notes |
|---|---|---|
| `playerId` | integer | Joins to `players.wyId` except for four England bench ids missing from the players file. |
| `goals` | string | `null`, `0`, `1`, `2`, `3`, `4` on England lineups. `null` and `0` both occur. |
| `ownGoals` | string | `0`, `1`, `2`. The value `2` is too common to use as an own-goal count. Encoding unknown. |
| `redCards` | string | `0`, or a number from 10 to 99. Not a credible count. Inferred minute. See the audit. |
| `yellowCards` | string | `0`, or a number from 2 to 97. Not a credible count. Inferred minute. See the audit. |

### Substitution row

| Field | Type seen | Notes |
|---|---|---|
| `playerIn` | integer | Player coming on. |
| `playerOut` | integer | Player going off. Three England rows replace a player who had come on in the same team-match. |
| `minute` | integer | England values 3 to 95. No seconds. |

On five England team-matches, `substitutions` is the string `null` instead of a list.

## Name maps

These 2020 CSV files were read. Phase 1B checked them against `events_England.json` only.

### eventid2name.csv

Header: `event,subevent,event_label,subevent_label`. 36 data rows.

`event_label` values: Duel, Foul, Free Kick, Goalkeeper leaving line, Interruption, Offside, Others on the ball, Pass, Save attempt, Shot.

The paper's data-records text lists seven event types (pass, foul, shot, duel, free kick, offside, and touch). This later map has ten labels. All ten labels occur in the England events. The paper's shorter list is not the file's event vocabulary.

### tags2name.csv

Header: `Tag,Label,Description`. 59 data rows.

Labels include `Goal`, `own_goal`, `assist`, `keyPass`, `red_card`, `yellow_card`, `second_yellow_card`, and `accurate`. No label or description in the file is expected goals, `xg`, a market value, or a price.

## Event object (`events_England.json`)

The file is a JSON list of 643,150 objects. Every object has these keys:

| Field | Observed type | Notes |
|---|---|---|
| `id` | int | Unique. No nulls and no duplicates. |
| `eventId` | int | Present on every row. |
| `eventName` | str | One of the ten labels in `eventid2name.csv`. |
| `subEventId` | int, or an empty string | Empty string on all 1,558 Offside rows. |
| `subEventName` | str | Empty string on the same 1,558 Offside rows. The name map expects subevent 60 for Offside. |
| `tags` | list of objects | 910,134 tag objects. Each object has only `id`. No unknown tag id. |
| `eventSec` | float, or int on 7 rows | Seconds from the start of the half. No negative value and none over 3,600. |
| `matchId` | int | All 380 England match ids occur. No event points outside that file. |
| `matchPeriod` | str | `1H` or `2H` only. |
| `playerId` | int | `0` on 48,031 rows. Every other id is in `players.json` and in that match squad. |
| `positions` | list of `{x, y}` | Two points on 643,032 rows. One point on 118 Fouls. Coordinates are numeric and inside 0–100. |
| `teamId` | int | Always a team in `teams.json` and one of the two teams in the match. |

Tag ids used for the counts, resolved from `tags2name.csv`: `accurate` 1801, `not accurate` 1802, `assist` 301, `keyPass` 302, `Goal` 101, `red_card` 1701, `yellow_card` 1702, `second_yellow_card` 1703.

## Player-match participation (Phase 2B)

Built by `src/build_player_participation.py` from `matches_England.json`. One row per player in a lineup or on a bench. Event counts are added after the status is chosen. The CSV is gitignored under `data/processed/`.

| Column | Meaning |
|---|---|
| `match_id`, `team_id`, `player_id` | Source identifiers. Together they are unique. |
| `competition_id`, `season_id` | From the match. Observed values are 364 and 181150. |
| `in_starting_lineup`, `on_bench`, `entered_as_substitute` | Booleans from the formation lists. |
| `unused_substitute` | Bench, not in the lineup, not `playerIn`, and the substitution list is a real list. |
| `participation_status` | `started`, `substitute_on`, `unused_substitute`, `unknown_bench`, or `contradictory`. |
| `participation_certainty` | `confirmed_on_pitch`, `confirmed_unused`, or `uncertain`. |
| `observed_entry_minute` | Substitution minute for `playerIn` only. Starters are blank. Blank is not zero. |
| `observed_substitution_exit_minute` | Substitution minute for `playerOut` only. |
| `observed_red_card_field` | Non-zero stored `redCards`. Not an exit minute. |
| `minutes_played` | Always empty. |
| `substitution_list_status` | `list`, `string_null`, `missing`, or `other`. |
| `evidence` | Which lists named the player. |
| `quality_flags` | Sorted flags, including `substitution_list_null`, `chained_substitution`, `on_pitch_with_zero_events`, and `missing_player_record`. |
| `event_count` | England events for that match, team, and player. `playerId` 0 is not attached. |
| `on_pitch_with_zero_events` | Confirmed on-pitch evidence and `event_count` 0. |
| `in_provisional_young_forward_cohort` | Role `Forward` and completed age 18–23 on 1 August 2017. |

`unknown_bench` is used when the substitution list is the string `null`. Those players are not coded as unused.

## Player features (Phase 2C)

Built by `src/build_player_features.py`. The match file has one row for every Phase 2B participation row. Definitions are in `docs/metrics_specification.md`.

| Column | Meaning |
|---|---|
| `match_id`, `team_id`, `player_id`, `competition_id`, `season_id` | Identifiers. The first three are unique together. Observed competition and season are 364 and 181150. |
| `participation_status` | Copied from Phase 2B. Events do not change it. |
| `exposure_class` | `confirmed_on_pitch`, `confirmed_unused`, or `uncertain`. |
| `performance_comparable` | True only for a confirmed on-pitch row. This is an exposure flag, not a statement that the ratio is stable. |
| `event_count`, `shot_count`, `pass_attempts`, `accurate_passes`, `inaccurate_passes` | Observed counts. Accurate plus inaccurate equals pass attempts unless the row is flagged `pass_accuracy_tags_not_a_partition`. |
| `pass_accuracy` | Accurate passes divided by pass attempts. Blank when the denominator is 0. |
| `duel_count` and `duel_air`, `duel_ground_attacking`, `duel_ground_defending`, `duel_ground_loose`, `duel_other_subtype` | Published duel subtypes. `duel_other_subtype` is 0 in England. |
| `keypass_tag_count`, `assist_tag_count`, `goal_tag_count` | Tag counts. The matching `*_by_event_type` column splits them by `eventName`. |
| `shot_events_with_goal_tag` | Shot events that also have the Goal tag. Not a goals total. |
| `shot_origin_count`, `pass_start_count`, `pass_end_count` | How many coordinates were stored. The coordinates themselves are in `phase2c_player_match_coordinates.jsonl`. |
| `shot_origin_missing`, `pass_end_missing` | Shots without a first point, and passes without a second point. |
| `minutes_played` | Always empty. |
| `quality_flags` | Includes `confirmed_appearance_with_zero_events`, `unused_row_has_events`, and `unknown_row_has_events`. |

Phase 3A does not add a column. Seven `unused_substitute` rows that carry events stay unused and are quarantined from on-pitch sums. The case note is `docs/participation_event_conflicts.md`.

The season file sums counts from confirmed on-pitch rows only. It adds `confirmed_on_pitch_appearances`, `zero_event_confirmed_appearances`, `unknown_participation_rows`, `unused_substitute_rows`, `team_ids`, `team_count`, and `no_on_pitch_exposure`. The cohort file is the same grain, filtered to the 39 provisional young forwards, including the nine with no on-pitch exposure.

## Fields that are absent from the inspected files

No inspected object contains expected goals, a market value, a transfer fee, a sub-role, a lineup position, a formation string, or a stored minutes-played value. The Goal tag is not a single goal total: in England it also sits on Save attempt and Free Kick events.
