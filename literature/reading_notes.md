# Reading notes

**Date:** 10 November 2026  
**Status:** Working notes for Jihed. Not text for the slides or the paper.  
**Rule:** A number below is either from the paper's own text or from this project's audit. The two are not mixed.

The approved research question is still the charter question. These notes explain what the papers do and do not allow that question to claim.

## L01 — Pappalardo et al. (2019), Scientific Data

Full text read: https://doi.org/10.1038/s41597-019-0247-7

The paper's claim is that public soccer-logs can support measurement of individual and team performance, and questions about success and failure. The collection procedure is human tagging. Three operators are described for a standard match: one per team and a supervising operator. An automatic check looks for inconsistent duels and impossible event sequences, and a manual check covers sample matches.

That is a description of Wyscout's process. It is not a reliability coefficient for the England file. Our audit is the check that applies to the local extract: 643,150 England events, unique event ids, ten event names, empty Offside subtypes on 1,558 rows, and `playerId` 0 on 48,031 events.

The paper's rounded totals ("around 1,941 matches", "around 4,299 players") should not be pasted over the local counts. The local players file has 3,603 rows. The paper cites collection version v2. The manifest records version v5.

Coordinates are percentages in the range 0 to 100 from the attacking team's perspective. That is enough to plan a shot or pass map. It is not a measured metre location, and the paper's example of a shot module is not the same thing as an expected-goals value. No expected-goals field was found in the local files.

The paper lists match duration as Regular, ExtraTime, or "Penalities". The local England matches are Regular. That spelling difference was already recorded in Phase 1A. It does not change the England scope.

## L02 — Pappalardo et al. (2019), PlayeRank

Full HTML read: https://doi.org/10.1145/3343172

PlayeRank is a rating and a ranking, not a data dictionary. The learning step has two parts. Feature weights are learned by relating team-level event features to the match result. Roles are learned by clustering the average coordinates of each player's events. A player can be assigned to more than one role. The rating is a weighted combination of features, with an optional goals term.

The useful argument for this project is the authors' own criticism of earlier metrics: a pass-only or shot-only number ignores other actions, and a rating that ignores role compares players who were asked to do different jobs. Their role detector exists because the logs do not already contain a stable on-pitch position.

This project cannot copy that solution. The England lineups have no position and no formation string. Average event coordinates could later be plotted as a description of where a forward's events occurred. That plot would not be a PlayeRank role, and it would not identify a central striker.

The validation uses scout judgements that are not in the local files. `playerank.json` was left undownloaded because it is a derived ranking. Reproducing the model would also be a machine-learning task, which Phase 2A does not do.

A match result is a team outcome. Using it as a teacher signal does not make the resulting score a measure of a young forward's recruitment value.

## L03 — Decroos, Bransen, Van Haaren, and Davis (2019)

Full PDF read: https://doi.org/10.1145/3292500.3330758

The paper treats recruitment as a reason to value actions rather than goals alone. VAEP converts vendor events into SPADL, estimates the chance of scoring and conceding from a short action window, and turns the change into an action value. The player rating divides the sum of action values by minutes and scales to 90.

Two vendor findings matter before any model is considered:

- The authors write that Wyscout does not record exact end locations for shots.
- They write that Wyscout records a duel between two players as two events.

The second point fits the local file. Duel counts are event counts, not unique contests. A player-level duel count must also drop `playerId` 0. The first point limits a shot map: origin coordinates can be plotted, but the map must not be described as the place where the shot ended.

The paper's limitations section is the reason VAEP is not the selected method. It values on-the-ball actions only. It is easier to produce a high value in a weaker league or a stronger team. The ratings are harder for a scout to audit than a count. Their young-player tables also use a 900-minute filter and market values. This project has no exact minutes and does not use market value.

The 900-minute rule is theirs. It is not a threshold for the England cohort.

## L04 — Mackenzie and Cushion (2013)

Full text read from a ResearchGate PDF of the journal article. Publisher page: https://doi.org/10.1080/02640414.2012.746720. Cite the journal, not ResearchGate.

The review's own count of its literature: among 44 technical articles, 10 used samples of 100 matches or more; of the other 33, 22 used fewer than 36 matches and 6 used fewer than 10. The authors treat that as a generalisation problem. They also treat missing operational definitions, and classifications that change between papers, as a reason that results cannot be compared.

For this project the transfer is methodological. Thirty on-pitch forwards in one season are a case, not a population of young forwards. A definition has to say whether a shot is `eventName == Shot`, whether an accurate pass is a Pass plus tag 1801, and whether a Goal tag on a Save attempt is excluded. Those definitions are in `docs/metrics_decisions.md`.

The review's call for research on coach and athlete learning is outside this assessment. The project does not study how a scout learns from a chart. It can only say what a chart would show and what it cannot show.

## L05 — O'Donoghue, Papadimitriou, Gourgoulis, and Haralambis (2012)

Abstract only: https://doi.org/10.1080/24748668.2012.11868590

The abstract says that significant effects from events in nine matches disappeared when the unit was the match. The recommendation is to use whole performances as the unit of analysis.

That is enough to block one mistake: a test that treats each of the 643,150 events as an independent case. It is not enough to design a test. The full paper was not opened, so the notes do not describe their statistic, their variables, or their match sample beyond the abstract's "9 matches".

The DOI record spells the third author Vassilios. RePEc spells Vasilios. The matrix uses the DOI spelling and records the variant.

## L06 — Altmann, Forcher, Woll, and Härtel (2023)

Full text read: https://doi.org/10.5114/biolsport.2023.123320

Effective playing time in their Bundesliga sample, after removing stoppages, substitutions, injuries, and goals from the clock, averaged 57.45 ± 4.31 minutes, with a minimum of 47.00 and a maximum of 70.58. Total distance and accelerations were positively related to that time. Sprinting distance and maximum velocity were not related in the same direction. Forwards were the position with the largest negative relationships for sprinting distance and maximum velocity.

The sample rule is as important as the correlations. They used 267 of 306 matches, dropped matches with a dismissal, and kept only outfield players who played the whole match. Substitutes are invisible in their results.

This does not measure England 2017/18 event exposure. It does show that "90 minutes" is not what the ball was in play, and that a filter for complete appearances changes who is studied. Our audit already found that the last event in a half is only a lower bound, and that the Whistle subevent is not the final whistle. Altmann et al. are cited for the interpretation problem, not for a number that can be subtracted from our matches.

## L07 — Perin, Vuillemot, Stolper, Stasko, Wood, and Carpendale (2018)

Abstract and reference list only: https://doi.org/10.1111/cgf.13447

The abstract sorts sports data into box-score summaries, tracking data, and metadata, and it values visualisation work that starts from a real dataset, a real task, and a domain reader. The Wiley page gives volume 37, issue 3, pages 663–686, first published 10 July 2018.

The article body was not available. No chart in the storyboard is attributed to a recommendation inside that body. The design rule used here is the one the abstract does state: each figure needs a question, a dataset, and a reader. The scout is that reader. The module assessor is the other reader.

The DOI metadata uses the spelling Périn. The Wiley article header uses Perin. Both are recorded. The matrix uses Perin as printed on the article header.

## What the set does not support

- A claim that event data identify future elite forwards
- A per-90 ranking, a VAEP ranking, or a PlayeRank-style score
- A reliability coefficient for the local Wyscout tags
- A statement that any particular chart improves recruitment decisions
- Market value, transfer fees, or current-season advice
