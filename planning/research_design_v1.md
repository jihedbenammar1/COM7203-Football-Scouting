# Research design, version 1

**Date:** 10 November 2026  
**Status:** Proposal for review. Not the assessed slides and not a result.  
**Phase:** 2A. No new leagues, no model, no dashboard, no player ranking.

Phase 2B, later the same day, added a player-match participation table. That work is recorded in `docs/participation_validation.md`. It does not change the question or the metric rules in this design.

## 1. Approved question and proposed question

**Approved question, still in force (D001, D018):**

How can event-level football data and appropriate visualisations support the identification and comparison of young attacking players for recruitment decision support?

This design does not replace that sentence. A replacement needs your acceptance in the decisions log.

**Why the approved wording is now too wide**

The England audit answers part of the question and blocks other parts.

- "Identification" can be read as discovering talent or predicting a career. The files are one historical season. They contain no future outcome, no scout grade, and no market value.
- "Young attacking players" is wider than the only group the files can count. The countable group is source role `Forward`, aged 18–23 under a proposed rule. Central strikers have no field.
- "Event-level football data" is not a general data type here. It is one competition: English first division, `wyId` 364, season `181150`, 380 matches, 643,150 events.
- "Appropriate visualisations" is still open. A chart is appropriate only if its denominator exists. Exact minutes do not.

**Proposed question (D024, provisional, not adopted):**

To what extent can published Wyscout event frequencies, within-event ratios, and auditable visualisations support the comparison of young forwards in the 2017/18 English first division when exact playing time cannot be reconstructed?

The proposed question keeps the approved aim, which is comparison for a recruitment reader. It drops identification-as-prediction, names the league and season, and states the minutes limit inside the question.

**Scope if the proposed question is accepted**

In scope: the 30 forwards in the provisional cohort who have at least one event; event names and tags already checked in Phase 1B; charts that show counts, ratios with their denominators, and locations. The 9 bench-only players stay in the cohort description and out of the event profiles.

Out of scope: other leagues inside `events.zip`, StatsBomb, per-90 rates, expected goals, market value, PlayeRank, VAEP, a composite score, a causal claim, and advice about a current club.

**Scope if the approved question is kept**

The same limits still apply. The slides would have to say that "identification" is operationalised as describing who is in the cohort, not as finding the best future forward. That is a narrower reading, and it should be said aloud so the wording does not promise a ranking.

## 2. CRISP-DM

CRISP-DM remains the organising process from the charter (D004). The official brief is still absent from `docs/assessment_briefs/`, so the module's acceptance of this named process is **TO VERIFY**. The CRISP-DM manual was not opened in the literature search and is not one of the seven papers.

| Phase | State on 10 November 2026 | What this design adds |
|---|---|---|
| Business understanding | Charter and the question critique above | A scout is the reader. The product is a comparison with its limits, not a shortlist. |
| Data understanding | Phase 1A and 1B complete for England | No further download. The literature is now part of this phase. |
| Data preparation | Not started | Later code may build a player-event table from the raw JSON. Raw files stay unchanged. |
| Modeling | Not started | The selected "model" is descriptive. It is not a trained model. |
| Evaluation | Not started | Sensitivity to the age date and to a minimum event count, after the table exists. |
| Deployment | Not started | Figures only after the table exists. A dashboard wireframe is a plan, not a file. |

Assessment 1 can present the first two phases and the proposed method. Assessment 2 is where the table and the figures are produced.

## 3. Selected methods

The selected analysis is descriptive and uses only labels already published in `eventid2name.csv` and `tags2name.csv`.

1. **Event frequencies for the 30 on-pitch players.** Shot, Pass, and Duel, using the Phase 1B rules. Duels with `playerId` 0 are excluded from a player total. These are counts of recorded events, not minutes-adjusted rates.
2. **Within-event ratios.** Accurate passes divided by that player's passes. Shot events divided by that player's events. Duel subtype counts divided by that player's duels. Each ratio is reported beside its denominator. A ratio with a very small denominator is unstable and is not a quality score.
3. **Exposure context that is not minutes.** Number of matches in which the player has at least one event, and the squad status already defined in Phase 1A (started, substitute, or both). These describe opportunity to appear in the log. They do not estimate minutes.
4. **Location plots for events that have coordinates.** Shot origins, and pass start and end points, on the 0–100 attacking-team scale. These are descriptions of where recorded events sit.
5. **Sensitivity, after the player table exists.** Repeat the cohort at the season's first and last dates, which Phase 1A already showed moves the squad-forward count from 39 to 38 and 37. Repeat the profiles with and without players below a stated event-count cut. The cut is not chosen in this document, and no player is dropped yet.

No player values are calculated in Phase 2A.

## 4. Alternatives considered

| Alternative | What it would add | Why it is not selected now |
|---|---|---|
| Per-90 rates | A common scale for players with different exposure | Exact minutes are not established (D021). Altmann et al. (2023) show that even a full match has a variable effective time, in a different dataset. Inventing 90 minutes would create the ranking the audit refused. |
| Goals and assists as single totals | Familiar scouting numbers | The Goal tag sits on shots, save attempts, and free kicks. The assist tag is not only on passes, and the tag map does not define the rule (D020). |
| PlayeRank or `playerank.json` | A role-aware score compared with scouts in the 2019 paper | It is a learned ranking. The local files have no scout grades and no lineup position. The derived file was not downloaded. |
| VAEP | A context-aware action value aimed at recruitment | It needs a trained model and a minutes denominator. Decroos et al. (2019) also warn about league and teammate context. Phase 2A does not train a model. |
| Expected goals | A shot-quality scale | No such field or label exists in the local files or name maps. |
| A weighted composite | One number for a shortlist | Mackenzie and Cushion (2013) criticise predictive summaries that lack clear definitions. A weight would be a new claim. It can be discussed only after the separate counts exist. |
| Clustering or a second machine-learning method | An alternative grouping | Optional in the charter, and only as a comparison. It is not needed to answer the proposed question. |
| Five-league comparison | A larger sample | Other leagues were not parsed. Decroos et al. (2019) argue that valuable actions are easier in some leagues than others. Expansion is a later decision, not the next task. |
| Inferential tests on event rows | A p-value | O'Donoghue et al. (2012), from the abstract only, found that event-level tests can invent a difference that the match-level test does not support. The full paper is unread, so no test is specified. |

The selected methods fit the question because they compare observable actions without a denominator the file does not contain. They do not fit a question that asks who the best signing is.

## 5. Limits that the method must keep visible

**Missing exact minutes.** Substitution minutes exist. Stoppage is visible only as `eventSec` beyond 45 minutes, and the last event is a lower bound. Card fields match card-tag times. They are not time on the pitch. Five team-matches store substitutions as the string `null`.

**Small sample.** Thirty players with events, nine bench-only, one season, one competition. Mackenzie and Cushion (2013) treat samples of this kind as a weak base for a general claim. The result is a case study.

**Selection bias.** The cohort is players who were already in a first-division squad and labelled Forward. Players without a parsed birth date cannot enter. Four England bench ids are missing from `players.json` and have no events. Bench-only players have no event profile. A scout who sees only the 30 is not seeing the forwards who did not play.

**Incomplete positions.** Four roles exist. Lineups have no coordinate and no formation. A forward profile mixes central and wide roles. Average event location can describe the events. It cannot correct the label.

**Historical data.** The season ends on 13 May 2018 UTC. Nothing in the file says how these players performed later. The study cannot recommend a current signing.

**Tags and definitions.** Tag ids used for the counts are the published labels: accurate 1801, not accurate 1802, Goal 101, assist 301, keyPass 302. Offside subtypes are empty on every Offside row. Duels can represent two records of one contest. `playerId` 0 is a sentinel, mostly on interruptions and some duels, not a person.

**Ethics and law.** The files are CC BY 4.0. Figures need the attribution the licence requires. The wording of that credit is still to be copied from the licence text. Player names and birth dates are personal data even though the players are professionals and the release is public. Slides should not publish a ranked list of named young players. Aggregate methods and, if a named example is necessary, a small attributed comparison are safer. There is no basis for a claim about price, character, or future ability.

## 6. What Phase 2A does not do

It does not compute the player table, choose the event-count cut, draw the figures, or accept the proposed question. Those wait for review.
