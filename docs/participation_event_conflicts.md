# Participation and event conflicts

**Date:** 10 November 2026
**Script:** `src/exploratory_analysis.py`, function `investigate_conflicts`
**Rule:** No player was reclassified. The raw event file was not edited. These 82 events stay on the match feature row and stay out of confirmed on-pitch season sums.

Phase 2C found seven `unused_substitute` rows with 82 events. This note checks each one against the lineup, the bench, the substitution list, and the events in that team-match. The participation rule is unchanged: a player on the bench, absent from the lineup, and absent from `playerIn`, with a real substitution list, remains `unused_substitute`.

`eventSec` in the second half is seconds from the start of that half in the event file. Dividing it by 60 places the event in the half. It is not minutes played.

## Why there is no correction

In every sustained case, each player named as `playerIn` also has at least one event in the same team-match. A simple swap, "the list named the wrong incoming player and the event id is the true one", is therefore not identified. The opposite claim, that the event `playerId` is wrong, is not identified either. No external match report is used to break the tie. Reclassifying any of these players would choose one Wyscout table over the other without evidence that decides which table is wrong.

The recommended treatment for all seven is **retain and quarantine**.

## The seven records

### 1. Match 2499887, team 1627, player 434159

| Item | Evidence |
|---|---|
| Match | West Bromwich Albion v Liverpool, 13 December 2017, 20:00 UTC. Label in the file: Liverpool - West Bromwich Albion, 0 - 0. |
| Player | S. Field, Midfielder, born 1998-05-08. Not in the provisional forward cohort. |
| Squad | On the bench. Not in the lineup of 11. Not `playerIn`. |
| Substitutions | J. Rodriguez on at 71 for player 8686 (11 events). C. Brunt on at 79 for player 25537 (9 events). |
| Events | 1. Second half, `eventSec` 2779.77. Foul, subtype Out of game foul, yellow-card tag 1702. |
| Window | 7 distinct teammate ids have a second-half event within 30 seconds. |

**Possible explanations.** A single out-of-game foul with a yellow-card tag is compatible with a bench incident. It is also compatible with one mis-attributed event. The file does not decide.

**Impact.** One event. Outside the cohort, so the cohort on-pitch totals do not move.

**Treatment.** Retain the event. Keep `unused_substitute`. Exclude it from on-pitch sums.

### 2. Match 2499906, team 1627, player 8958

| Item | Evidence |
|---|---|
| Match | West Bromwich Albion v Stoke City, 23 December 2017, 15:00 UTC. |
| Player | J. Rodriguez, Forward, born 1989-07-29. Outside the age rule, so not in the provisional cohort. |
| Squad | On the bench. Not in the lineup. Not `playerIn`. |
| Substitutions | N. Chadli on at 46 (12 events). O. Burke on at 81 (8 events). |
| Events | 27, all second half, `eventSec` 1081.61 to 2828.88. Pass 13, Duel 7, Others on the ball 4, Shot 2, Offside 1. |
| Window | 12 distinct player ids, including Rodriguez. |

**Possible explanations.** The sequence would fit a substitution that the list does not name. Chadli and Burke, who are named, also have events, and 12 ids appear in the same window. That is more than a simple one-for-one swap, and it is not proof that Rodriguez was the twelfth on-pitch player.

**Impact.** 27 events, including 2 shots, stay out of on-pitch season totals. Rodriguez is not one of the 39.

**Treatment.** Retain and quarantine.

### 3. Match 2499921, team 1628, player 8049

| Item | Evidence |
|---|---|
| Match | Crystal Palace v Manchester City, 31 December 2017, 12:00 UTC. |
| Player | Lee Chung-Yong, Midfielder, born 1988-07-02. Not in the cohort. |
| Squad | On the bench. Not in the lineup. Not `playerIn`. |
| Substitutions | M. Kelly on at 20 (19 events). J. Puncheon on at 74 (3 events). |
| Events | 1. Second half, `eventSec` 3103.61. One accurate simple pass. |
| Window | 5 distinct player ids around that single timestamp. |

**Possible explanations.** One late pass, after the recorded substitutions, is too little to treat him as on the pitch. It can be a wrong id or a touch that the substitution list does not explain.

**Impact.** One pass. Not in the cohort totals.

**Treatment.** Retain and quarantine.

### 4. Match 2499968, team 1611, player 3413

| Item | Evidence |
|---|---|
| Match | Manchester United v Tottenham Hotspur, 31 January 2018, 20:00 UTC. |
| Player | Ander Herrera, Midfielder, born 1989-08-14. Not in the cohort. |
| Squad | On the bench. Not in the lineup. Not `playerIn`. |
| Substitutions | M. Fellaini on at 63 (2 events). Juan Mata on at 63 (15 events). |
| Events | 14, all second half, `eventSec` 1609.91 to 2787.82. Pass 7, Duel 6, Foul 1. |
| Window | 11 distinct player ids. |

**Possible explanations.** Fourteen events look like a spell on the pitch, and Fellaini's two events are thin. Mata has 15 events, so the list is not empty of real participation. The thin count for Fellaini does not prove that Herrera's id should replace Fellaini's.

**Impact.** 14 events. Not in the cohort totals.

**Treatment.** Retain and quarantine.

### 5. Match 2500025, team 1639, player 3326

| Item | Evidence |
|---|---|
| Match | Stoke City v Everton, 17 March 2018, 14:00 UTC. |
| Player | Jesé Rodríguez, Forward, born 1993-02-26. Not in the provisional cohort under the 1 August 2017 age rule. |
| Squad | On the bench. Not in the lineup. Not `playerIn`. |
| Substitutions | E. Choupo-Moting on at 72 (1 event). S. Berahino on at 76 (9 events). |
| Events | 15, all second half, `eventSec` 2053.02 to 2897.62. Duel 10, Pass 4, Others on the ball 1. |
| Window | 10 distinct player ids. |

**Possible explanations.** Choupo-Moting has only one event, so a mis-named substitution is plausible. That one event still exists, and Berahino has nine. The metadata and the events disagree. They do not say which field to edit.

**Impact.** 15 events. Not in the cohort totals.

**Treatment.** Retain and quarantine.

### 6. Match 2500032, team 1612, player 25393

| Item | Evidence |
|---|---|
| Match | Liverpool v Crystal Palace, 31 March 2018, 11:30 UTC. |
| Player | D. Lovren, Defender, born 1989-07-05. Not in the cohort. |
| Squad | On the bench. Not in the lineup. Not `playerIn`. |
| Substitutions | A. Lallana on at 65 (3 events). A. Oxlade-Chamberlain on at 65 (30 events). |
| Events | 23, all second half, `eventSec` 1482.42 to 2931.46. Pass 14, Others on the ball 5, Duel 4. Several of the "Others on the ball" events are clearances. |
| Window | 11 distinct player ids. |

**Possible explanations.** Clearances fit a defender, and Lallana has only three events, so a mis-named substitution is plausible. Oxlade-Chamberlain has 30 events. Role-typical events are not an identifier. The two records still disagree.

**Impact.** 23 events. Not in the cohort totals.

**Treatment.** Retain and quarantine.

### 7. Match 2500095, team 1625, player 71654

| Item | Evidence |
|---|---|
| Match | Manchester City v Southampton, 13 May 2018, 14:00 UTC. |
| Player | Ederson Santana de Moraes, Goalkeeper, born 1993-08-17. Not in the cohort. |
| Squad | On the bench. Not in the lineup. Not `playerIn`. |
| Substitutions | Gabriel Jesus on at 59 (14 events). Brahim Diaz on at 78 (9 events). P. Foden on at 82 (10 events). |
| Events | 1. Second half, `eventSec` 2937.03. Foul, subtype Out of game foul, yellow-card tag 1702. |
| Window | 2 distinct player ids around that timestamp. |

**Possible explanations.** A substitute goalkeeper can be tagged for an out-of-game foul without having played. The same single event can be a wrong id. Neither reading is proved. It is not evidence of on-pitch exposure.

**Impact.** One event. Not in the cohort totals.

**Treatment.** Retain and quarantine.

## Reconciliation after the decision not to relabel

| Quantity | Value |
|---|---:|
| Conflict rows | 7 |
| Conflict events | 82 |
| Rows whose status changed | 0 |
| Conflict rows inside the provisional cohort | 0 |
| Confirmed on-pitch events | 595,037 |
| `playerId` 0 events | 48,031 |
| File total | 643,150 |
| Cohort on-pitch events | 16,375 |

The 82 events are the sum of 1 + 27 + 1 + 14 + 15 + 23 + 1. Their event names are Pass 39, Duel 27, Others on the ball 10, Foul 3, Shot 2, and Offside 1. That split is unchanged from Phase 2C because the rows were not edited.
