# Data dictionary

**Status:** Phase 1A. Fields below were read from the local Figshare files. Event records were not opened.  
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
| `firstName`, `lastName`, `shortName` | string | The paper says `shortName2`. The file says `shortName`. |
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

These 2020 CSV files were read. They describe names. They do not prove that every code occurs in `events.zip`.

### eventid2name.csv

Header: `event,subevent,event_label,subevent_label`. 36 data rows.

`event_label` values: Duel, Foul, Free Kick, Goalkeeper leaving line, Interruption, Offside, Others on the ball, Pass, Save attempt, Shot.

The paper's data-records text lists seven event types (pass, foul, shot, duel, free kick, offside, and touch). This later map has ten labels. The events file was not opened, so neither list is confirmed against the event records.

### tags2name.csv

Header: `Tag,Label,Description`. 59 data rows.

Labels include `Goal`, `own_goal`, `assist`, `keyPass`, `red_card`, `yellow_card`, `second_yellow_card`, and `accurate`. No label or description in the file is expected goals, `xg`, a market value, or a price.

## Event object

Not read. The paper lists these event fields: `eventId`, `eventName`, `subEventId`, `subEventName`, `tags`, `eventSec`, `id`, `matchId`, `matchPeriod`, `playerId`, `positions`, `teamId`. Treat that list as the paper's description until `events.zip` is opened. `matchPeriod` in the paper can be `1H`, `2H`, `E1`, `E2`, or `P`. `eventSec` is seconds from the start of the current half. That field is the closest published route to half length, and it was not checked.

## Fields that are absent from the inspected files

No inspected object contains expected goals, a market value, a transfer fee, a sub-role, a lineup position, a formation string, or a stored minutes-played value.
