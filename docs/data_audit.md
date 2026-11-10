# Data audit

**Phase 1A date:** 7 November 2026. Metadata and matches.  
**Phase 1B date:** 7 November 2026. England events only.  
**Scope:** English first division, 2017/18, as the pilot.  
**Scripts:** `src/audit_wyscout.py`, `src/audit_england_events.py`  
**Manifest:** `data/provenance/wyscout_figshare_manifest.json`  
**Research question:** unchanged.

The Phase 1A sections below keep the metadata findings. Where they say the events archive was not opened, that was true on the first pass. The Phase 1B section is the event-record check.

This note records what was downloaded, what the files contain, and whether a young-forward comparison is feasible. It is not a player ranking and it does not estimate per-90 rates.

`docs/assessment_briefs/` was empty on this date, so official module wording was not re-checked here. Weights and templates remain to be confirmed against the briefs.

## Source

The public collection is *Soccer match event dataset*, Figshare collection 4415000, version 5 on the retrieval date.

- Collection page: https://figshare.com/collections/Soccer_match_event_dataset/4415000
- DOI seen in the API: https://doi.org/10.6084/m9.figshare.c.4415000.v5
- Figshare citation: Pappalardo, Luca; Massucco, Emanuele (2019). Soccer match event dataset. figshare. Collection. https://doi.org/10.6084/m9.figshare.c.4415000.v5

The data-descriptor paper was read from https://www.nature.com/articles/s41597-019-0247-7 and checked against the Crossref record for DOI 10.1038/s41597-019-0247-7.

- Pappalardo, L., Cintia, P., Rossi, A., Massucco, E., Ferragina, P., Pedreschi, D., & Giannotti, F. (2019). A public data set of spatio-temporal match events in soccer competitions. *Scientific Data, 6*, Article 236. https://doi.org/10.1038/s41597-019-0247-7
- Published online 28 October 2019. Crossref licence URL: https://creativecommons.org/licenses/by/4.0

Every retrieved article also reports the licence name `CC BY 4.0`. Attribution is required when figures from these files are published. The exact wording for the slides is still to be taken from the licence and the module brief.

Reference 21 of the paper cites collection version **v2**. The download used version **v5**, which is the version the API returned on 7 November 2026. The files are therefore the current public originals. They are not claimed to be the same bytes as the v2 snapshot cited in the paper.

No Kaggle copy, GitHub reprocess, or other mirror was used. The PlayeRanks article in the same collection (`playerank.json`, 6,241,757 bytes, DOI 10.6084/m9.figshare.9361148.v1) is a derived ranking file. It was not downloaded.

## What was obtained

Downloads used the `download_url` on each Figshare file record. Local size and MD5 match the API. SHA-256 was computed locally.

| File | Bytes | Article DOI |
|---|---:|---|
| `competitions.json` | 1,209 | 10.6084/m9.figshare.7765316.v4 |
| `teams.json` | 27,404 | 10.6084/m9.figshare.7765310.v3 |
| `players.json` | 1,737,347 | 10.6084/m9.figshare.7765196.v3 |
| `matches.zip` | 645,097 | 10.6084/m9.figshare.7770422.v1 |
| `eventid2name.csv` | 1,001 | 10.6084/m9.figshare.11743836.v1 |
| `tags2name.csv` | 1,754 | 10.6084/m9.figshare.11743818.v1 |

The two CSV maps were published on 28 January 2020. They are original Figshare files in this collection. They are not among the seven JSON datasets described in the October 2019 paper.

`matches.zip` is one archive for every competition, not an England-only file. It was small enough to retrieve. Inside it, unchanged, are:

| Member | Uncompressed bytes | Records |
|---|---:|---:|
| `matches_England.json` | 1,694,720 | 380 |
| `matches_France.json` | 1,707,222 | 380 |
| `matches_Germany.json` | 1,377,328 | 306 |
| `matches_Italy.json` | 2,019,196 | 380 |
| `matches_Spain.json` | 1,705,380 | 380 |
| `matches_European_Championship.json` | 312,151 | 51 |
| `matches_World_Cup.json` | 395,677 | 64 |

The seven members sum to **1,941** matches. The paper's narrative says "around 1,941 matches". That total matches. The paper's Table 1 did not appear as numbers in the HTML text that was read, so the paper's per-competition counts were not copied from the table.

## What Phase 1A left unopened

Phase 1A did not download `events.zip`. The student later placed that original file, and Phase 1B verified it. Figshare still does not offer a separate England events file. Coaches, referees, and `playerank.json` remain undownloaded.

## Competitions and the England pilot

`competitions.json` has 7 objects. The English competition is stored as:

| Field | Value in the file |
|---|---|
| `name` | English first division |
| `wyId` | 364 |
| `format` | Domestic league |
| `type` | club |
| `area.name` | England |
| `area.alpha3code` | XEN |
| `area.alpha2code` | empty |
| `area.id` | the string `"0"` |

The file does not use the name "Premier League". `matches_England.json` contains only `competitionId` 364. All 380 rows have `status` `Played`, `duration` `Regular`, and `seasonId` 181150. Gameweeks run from 1 to 38 with none missing. There are 20 distinct team ids, and each one is in `teams.json`. UTC kick-offs run from **2017-08-11 18:45:00** to **2018-05-13 14:00:00**.

The other files are single-competition as well. Domestic leagues in this zip fall between August 2017 and May 2018. The European Championship file runs from 2016-06-10 to 2016-07-10. The World Cup file runs from 2018-06-14 to 2018-07-15. Those two are not the 2017/18 club season. Euro and World Cup matches also use `ExtraTime` and `Penalties`. No England match does.

`dateutc` is the compact timestamp described in the paper. The audit uses that field. The separate `date` string carries a local offset, so a UTC date can differ from the local fixture date.

## Schemas that were actually read

Counts below are for the whole file unless the row says England.

### Players (`players.json`, 3,603 records)

Keys on every record: `birthArea`, `birthDate`, `currentNationalTeamId`, `currentTeamId`, `firstName`, `foot`, `height`, `lastName`, `middleName`, `passportArea`, `role`, `shortName`, `weight`, `wyId`.

`wyId` is unique. There is no sub-role, position slot, or market-value field.

`role` is an object with `name`, `code2`, and `code3`. The pairs are consistent on all 3,603 rows:

| name | code2 | code3 | Records |
|---|---|---|---:|
| Goalkeeper | GK | GKP | 426 |
| Defender | DF | DEF | 1,200 |
| Midfielder | MD | MID | 1,257 |
| Forward | FW | FWD | 720 |

Every `birthDate` parses as `YYYY-MM-DD`. The earliest is 1973-01-15 and the latest is 2002-10-15.

The paper says the players file has about 4,299 players. This file has 3,603. The players article is version v3, and the paper cites collection v2, so the published file may have changed after the paper. The 4,299 figure should not be quoted as the count of this download.

Other player-quality points:

- `middleName` is an empty string on all 3,603 rows.
- `currentTeamId` is an integer on 3,468 rows, JSON `null` on 91, and the string `"null"` on 44.
- `currentNationalTeamId` is an integer on 1,357 rows and the string `"null"` on 2,246.
- `height` is 0 on 77 rows and `weight` is 0 on 93 rows. Zero is present, but it is not a credible measured height or weight.
- `foot` is `right` (2,708), `left` (838), empty (48), the string `null` (4), or `both` (5).

`currentTeamId` is the team field described by the paper as the team the player plays for. It is a point-in-time club on the file, not a proven 2017/18 club. The England audit therefore defines appearance from match lineups and benches.

### Teams (`teams.json`, 142 records)

Keys: `area`, `city`, `name`, `officialName`, `type`, `wyId`. `wyId` is unique. `type` is `club` for 98 rows and `national` for 44.

### England match, team block, lineup, bench, substitution

Every England match has the keys `competitionId`, `date`, `dateutc`, `duration`, `gameweek`, `label`, `referees`, `roundId`, `seasonId`, `status`, `teamsData`, `venue`, `winner`, `wyId`. The paper's text says `roundID`. The file says `roundId`. The paper's player text says `shortName2`. The file says `shortName`.

`teamsData` is an object with two team-id keys. Each block has `coachId`, `formation`, `hasFormation`, `score`, `scoreET`, `scoreHT`, `scoreP`, `side`, `teamId`. All 380 matches have one `home` and one `away`. `hasFormation` is 1 on every England team block, and `formation` has only `bench`, `lineup`, and `substitutions`.

Lineup and bench rows have only `playerId`, `goals`, `ownGoals`, `redCards`, `yellowCards`. There is no position. Substitution rows have only `playerIn`, `playerOut`, `minute`.

England structure that is regular:

- 760 team-matches, each with a lineup of 11.
- Bench length 7 on 749 team-matches, 6 on 10, and 5 on 1.
- 2,083 substitution rows. `minute` is an integer from 3 to 95.
- No team-match has more than 3 substitution rows (598 have 3, 132 have 2, 25 have 1).
- 603 distinct player ids appear in a lineup, a bench, or as `playerIn`.
- 16 of those players appear for more than one of the 20 clubs.
- Ages of squad players with a player record, in completed years on 1 August 2017, run from 16 to 38.

England structure that is not regular:

- 5 team-matches store `substitutions` as the string `"null"` rather than a list. Those are the same 5 team-matches counted with no substitution rows. The file does not show a real empty list, so "no substitutions" is not confirmed for them. Match ids include 2500039, 2499990, 2499992, 2499980, and 2499941.
- 3 substitution rows have `playerOut` equal to a `playerIn` in the same team-match. A player who has come on is later replaced. Chained substitutions exist in this league file.
- 4 player ids appear on an England bench and are absent from `players.json`: 379199, 447214, 470819, 532900. They account for 5 bench rows. They have no birth date and no role in the download, so they are outside the age and role counts.
- `winner` disagrees with `score` on 2 matches. On both, the label and the score agree with each other and `winner` is 0:
  - wyId 2500012, label `Everton - Brighton & Hove Albion, 2 - 0`, home score 2, away score 0.
  - wyId 2499997, label `Watford - Everton, 1 - 0`, home score 1, away score 0.
  These two results were not checked against an external table. Inside the file, `label` and `score` agree and `winner` does not. Do not use `winner` on its own.
- Referee lists have length 4 on 377 matches, 3 on 1 match, and 0 on 2 matches. Coach ids were not joined, because `coaches.json` was not downloaded.

## Goals, cards, and own goals in the lineup

These fields were inspected. They were not turned into season totals for analysis.

On 8,360 England lineup rows (760 × 11), `goals` is a string:

| Stored value | Rows |
|---|---:|
| `null` | 4,380 |
| `0` | 3,196 |
| `1` | 698 |
| `2` | 76 |
| `3` | 8 |
| `4` | 2 |

`null` and `0` both occur, so `null` has not been shown to mean zero. No goal total is adopted. If the numeric strings are added and `null` is left out, the arithmetic sum is 882. That sum is not a validated count of league goals.

`ownGoals` is `0` on 7,394 rows, `1` on 22, and `2` on 944. Hundreds of lineup rows storing `2` is not a credible own-goal count for 380 matches, and the JSON does not define the code. The field is not usable until the encoding is explained.

`redCards` and `yellowCards` are not credible as counts. Non-zero `redCards` runs from 10 to 99 (37 rows) and never stores `1`. Non-zero `yellowCards` runs from 2 to 97 (1,061 rows) and never stores `1`. A player cannot receive 97 yellow cards in a match. The non-zero numbers sit in the same range as substitution minutes, and `0` is the other stored value. The working reading is that `0` means no card and any other value is the match minute. That reading is inferred from the values. It is not a label inside the JSON. All 37 non-zero lineup `redCards` rows are players who are not `playerOut` in that team-match, which fits a sending-off rather than a substitution, if the minute reading is right. Two bench rows also have a non-zero `redCards` value.

The 2020 tag map has tags named `red_card`, `yellow_card`, and `second_yellow_card`. Phase 1B compares those tags with the stored numbers. The comparison supports a card-minute reading. It does not turn the field into minutes played.

## Indicators that were not measured

| Indicator | Where it would have to be | What was found |
|---|---|---|
| Expected goals | Player, match, lineup, event-name map, tag map, England events | No field or label contains expected goals or `xg`. Phase 1B did not calculate it. |
| Market value | Player keys and England events | No such field. |
| Assists | Tag 301, label `assist` | Counted in Phase 1B as a tag frequency. The tag map does not define the assist rule. |
| Accurate minutes | Match file | Not stored. See below. |

## Age reference: 1 August 2017 is a proposal

Completed years are used. A birthday on the reference date counts as having reached that age. Under that rule, on 1 August 2017:

- a player born on 1 August 1999 is 18
- a player born on 2 August 1999 is 17
- a player born on 1 August 1994 is 23
- a player born on 2 August 1993 is 23
- a player born on 1 August 1993 is 24

The proposed cohort is ages 18 to 23 inclusive, so birth dates from 2 August 1993 through 1 August 1999.

1 August 2017 is ten days before the first observed England UTC kick-off (11 August 2017) and before the first observed kick-off of the other four league files. It is not a sensible reference date for Euro 2016.

The date is not final. Moving it changes who is included:

| Rule date | Squad forwards aged 18–23 |
|---|---:|
| 1 August 2017 (proposal) | 39 |
| 11 August 2017 (first England `dateutc`) | 38 |
| 13 May 2018 (last England `dateutc`) | 37 |

Relative to 1 August, 4 squad forwards are in the 18–23 group then but not on 13 May (they turn 24 during the observed window). 2 are in the group on 13 May but not on 1 August (they turn 18 during the window). The choice moves a handful of players. It still has to be written down, because a single date does not equal age on every match day.

## Young forwards and central strikers

**Central strikers cannot be counted.** Player records have one broad role. Lineups, benches, and substitutions have no position and no formation string such as 4-3-3. A count of central strikers would be an invention. The research question can still refer to young attacking players, operationalised as the source role `Forward`, with that limit stated.

**Young forwards can be counted** under a rule that is explicit and still provisional.

Definition used for the number 39:

- Competition `English first division`, `wyId` 364, file `matches_England.json`.
- The player appears in `formation.lineup`, `formation.bench`, or as `playerIn`.
- `players.json` `role.name` is `Forward`.
- Completed age on 1 August 2017 is 18 to 23 inclusive.
- Birth date parses as `YYYY-MM-DD`.

Result:

- 119 squad players are forwards, all with a parsed birth date.
- 39 of them are aged 18–23 on 1 August 2017.
- Of those 39: 2 only started, 8 only came on as a substitute, 20 both started and came on in different matches, and 9 were bench-only.
- The four numbers 2 + 8 + 20 + 9 = 39. They are a partition. "Started" and "came on" overlap, so they must not be added as if they were separate groups.
- None of the 9 bench-only players was on a team-match whose `substitutions` value was the string `null`. Their bench-only status is not an artefact of those 5 broken lists.
- On the same date, only 20 forwards aged 18–23 have `currentTeamId` pointing at one of the 20 England clubs. Only 18 of the 39 appearance-based players also have that current-team link. A cohort built from `currentTeamId` would drop players who actually appeared in 2017/18.

The age histogram for the 119 squad forwards on 1 August 2017 includes 1 player aged 16 and 3 aged 17. The proposed rule excludes them. Four England squad ids have no player record, so the forward count could still miss someone if one of those four was a young forward. Their role is unknown.

Thirty-nine is large enough for a descriptive, single-league comparison once a playing-time rule exists. It is a small cohort for a multi-position or multi-league model. Nine of the 39 have no recorded start and no recorded coming-on, so a minutes threshold will shrink the set further.

## Can playing time be reconstructed?

**Exact minutes: no. A documented approximation: possible, after the events file is checked.**

What the England match file does support:

- Who started, who was on the bench, and the integer minute of each recorded substitution, from minute 3 through minute 95.
- 56 substitution rows are after minute 90, so some stoppage-time changes are stored.
- A coming-on can later be replaced (3 rows). A minutes rule has to allow that chain.
- If the card-minute reading is confirmed, the 37 non-zero lineup `redCards` values are exit minutes for players who were not substituted.

What it does not support:

- The final whistle. There is no stoppage-length field. Assigning 90 minutes to every completed appearance drops stoppage. Assigning 95 would invent time for matches that ended earlier. The maximum observed substitution is 95, which is not the length of every match.
- Seconds. Substitution minutes are integers.
- The 5 team-matches whose substitution list is the string `null`.
- A confirmed red-card minute, until the inferred encoding is checked against events or the Wyscout documentation.
- Extra time, which does not appear in this England file but does appear in Euro 2016 and World Cup 2018. A method written for England should not be copied onto those competitions without a separate rule.

Per-90 rates are therefore not justified yet. The denominator would be an approximation with a bias that has not been measured.

## Phase 1B: England events

The student placed `data/raw/wyscout/events.zip` before this pass. The audit did not download it again and did not change the archive. Only `events_England.json` was extracted.

### Archive

| Check | Result |
|---|---|
| Local size | 77,323,413 bytes, matching the Figshare size |
| MD5 | `7c20e8647e7eda58d7838a0c7b1ec6ab`, matching Figshare `computed_md5` |
| SHA-256 | `877e015b716ffdeea18f04418e3f24fed307ed03c37ff305cabe1f47c4822a45` |
| Extracted England file | 188,888,614 bytes, equal to the zip member's uncompressed size |
| Extracted SHA-256 | `301599543aa1a7fa457bb8ef33c9fe860bf81dca65d418d618d68abcda3defad` |

Zip members, uncompressed then compressed:

| Member | Uncompressed | Compressed |
|---|---:|---:|
| `events_England.json` | 188,888,614 | 15,243,822 |
| `events_European_Championship.json` | 22,954,338 | 1,869,471 |
| `events_France.json` | 186,374,196 | 15,045,334 |
| `events_Germany.json` | 152,916,631 | 12,357,554 |
| `events_Italy.json` | 190,544,685 | 15,421,577 |
| `events_Spain.json` | 184,164,406 | 14,944,383 |
| `events_World_Cup.json` | 29,981,214 | 2,440,430 |

The other six members were not extracted and were not parsed.

### Schema and quality

The England file is a JSON list of **643,150** events. `id` is a unique integer on every row: 643,150 distinct values, no duplicates, no nulls. Every row has `eventId`, `eventName`, `eventSec`, `id`, `matchId`, `matchPeriod`, `playerId`, `positions`, `subEventId`, `subEventName`, `tags`, and `teamId`.

`eventSec` is numeric on every row (643,143 floats and 7 integers). None is negative and none is over 3,600 seconds. Periods are only `1H` (323,574) and `2H` (319,576). There is no extra time and no penalty period.

Event names, and they match the 2020 map labels:

| eventName | Rows |
|---|---:|
| Pass | 328,657 |
| Duel | 176,688 |
| Others on the ball | 51,085 |
| Free Kick | 36,423 |
| Interruption | 27,535 |
| Shot | 8,451 |
| Foul | 8,138 |
| Save attempt | 3,349 |
| Offside | 1,558 |
| Goalkeeper leaving line | 1,266 |

All 1,558 Offside rows store `subEventId` and `subEventName` as empty strings. Those pairs are absent from `eventid2name.csv`, which expects Offside subevent 60. For every pair that is in the map, the event name agrees with the map. No tag id falls outside `tags2name.csv`. The file contains 910,134 tag objects, and each object has only the key `id`.

Positions: 643,032 events have two points and 118 have one point. All 118 single-point events are Fouls. Every point has numeric `x` and `y`, and none falls outside 0–100.

### Links to matches, teams, and players

All 380 England matches have events. No event `matchId` falls outside that match file. Events per match run from 1,387 to 1,979, with a median of 1,691. Every `teamId` is in `teams.json` and is one of the two teams in that match.

The only `playerId` missing from `players.json` is `0`, on 48,031 events. Those same 48,031 events are the squad-link failures, so every real player id in the event file is in both `players.json` and that match's squad lists. `playerId` 0 is concentrated in Interruption (27,527), Duel (18,115), and Free Kick (2,277), with 60 Fouls, 41 Others on the ball, 6 Passes, 3 Offsides, 1 Shot, and 1 Save attempt. The four England bench ids that are missing from `players.json` do not appear as event `playerId` values.

The 18,115 unassigned duels split into Ground defending duel 6,206, Ground attacking duel 4,841, Ground loose ball duel 4,096, and Air duel 2,972.

### Published-label counts

These counts use the event names and tag labels in the 2020 maps. They are not new metric definitions.

| Rule used | Count |
|---|---:|
| `eventName` Shot | 8,451, all with subevent Shot |
| `eventName` Pass | 328,657 |
| Pass plus tag 1801 `accurate` | 271,280 |
| Pass plus tag 1802 `not accurate` | 57,377 |
| `eventName` Duel | 176,688 |
| Tag 302 `keyPass`, any event | 2,283, of which 1,749 are Passes |
| Tag 301 `assist`, any event | 617, of which 517 are Passes |
| Tag 101 `Goal` on a Shot | 914 |
| Tag 101 `Goal`, any event | 2,007 |

Every Pass has exactly one of tag 1801 or tag 1802. The two accuracy counts add to 328,657. Pass subtypes also add to 328,657: Simple pass 251,405, High pass 25,067, Head pass 21,332, Cross 12,251, Launch 10,247, Smart pass 5,881, Hand pass 2,474. Duel subtypes add to 176,688: Ground attacking duel 53,859, Ground defending duel 53,737, Air duel 37,760, Ground loose ball duel 31,332.

The Goal tag is not a shot-goal count. Of 2,007 Goal tags, 914 are on Shot, 1,019 are on Save attempt, and 74 are on Free Kick. The assist tag is also not confined to passes: Pass 517, Free Kick 76, Duel 16, Shot 4, Others on the ball 4. The keyPass tag splits as Pass 1,749, Free Kick 467, Duel 58, Shot 7, Others on the ball 2. The tag map names `assist` and `keyPass`. It does not state Wyscout's rule for either tag, so neither count is adopted as a conventional assist or key-pass total.

The own-goal tag appears on 27 Others on the ball events and 2 Pass events. That is a tag frequency, not an official own-goal table. The lineup `ownGoals` field remains unusable.

Expected goals, market value, exact minutes, and per-90 rates were not calculated.

### Young-forward cohort

The Phase 1A rule is unchanged: squad appearance, `role.name` Forward, completed age 18–23 on 1 August 2017. That rule still selects 39 players. Squad lists put 30 of them on the pitch at least once and 9 on the bench only.

All 30 on-pitch players have at least one event. All 9 bench-only players have zero events. The group totals below are therefore the 30 on-pitch players. They are not a ranking and they are not per 90 minutes.

| Group total | Value |
|---|---:|
| Events | 16,375 |
| Passes | 6,450 |
| Accurate passes | 5,027 |
| Duels | 7,347 |
| Shots | 587 |
| Assist tags | 41 |
| keyPass tags | 84 |

### Playing time

`eventSec` is seconds from the start of the current half. The last event in a half is a lower bound on the half, not the final whistle. In the first half the maximum `eventSec` has median 2,814.51 seconds, about 46.9 minutes. It exceeds 45 minutes in 377 of 380 halves and 50 minutes in 10. In the second half the median maximum is 2,943.72 seconds, about 49.1 minutes. It exceeds 45 minutes in 379 halves and 50 minutes in 92.

The subevent `Whistle` is not an end marker. It appears in 83 first halves and 80 second halves, and its median `eventSec` is about 29.1 minutes in the first half and 27.5 minutes in the second.

The lineup card fields do match card-event times under a clock of `eventSec / 60` in the first half and `45 + eventSec / 60` in the second. There are 22 `red_card` tag events. All 22 have a non-zero stored red value, and 21 are within one minute of that clock (median absolute difference 0.39 minutes). There are 19 `second_yellow_card` tag events. Seventeen of them match a stored red minute, all within one minute. The 39 non-zero stored red rows are exactly those 22 red tags plus those 17 second-yellow tags, with none left over. Two second-yellow tags have no stored red value. Yellow tags: 1,180 events, 1,178 compared with a stored yellow minute, 1,074 within one minute, median absolute difference 0.54 minutes. Two stored non-zero yellow rows have no yellow tag.

That supports reading the stored card numbers as card minutes. It does not give minutes played. Entry still depends on the substitution chain, five team-matches still store substitutions as the string `null`, and the final whistle is not in the file. Exact minutes and per-90 rates remain unjustified.

## Recommendation

**Keep the English first division (`wyId` 364) as the single-league case. Do not expand to the other leagues in the next step. Do not drop this dataset.**

Event frequencies for shots, passes, pass accuracy, and duels can be counted from the published labels, with the playerId 0 duel caveat. Goal, assist, and keyPass tags can be reported only with the event type attached. Exact minutes and per-90 rates should stay out of the comparison until a minutes method is written and its error is measured. Central strikers still cannot be identified. The age rule is still the 1 August 2017 proposal.

StatsBomb was not audited. Rankings, dashboards, models, and slides were not built.

## Reproduce

```text
py -3 src/audit_wyscout.py
py -3 src/audit_england_events.py
py -3 -m unittest discover -s tests -v
```

The second script reads the local zip and the extracted England file. It does not download. Compare `data/processed/phase1b_england_events_summary.json` with this note. If a count here disagrees with the script, the script on these files is the check to trust, and this note should be corrected.
