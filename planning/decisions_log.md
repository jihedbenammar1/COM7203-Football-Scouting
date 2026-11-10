# Decisions log

Record scope, data, and method decisions here as they are made. Status values:

- **Accepted** — in force for the project.
- **Provisional** — working assumption, not yet checked.
- **TO VERIFY** — blocked until a named check is done.
- **Superseded** — replaced; keep the row and point to the new ID.

Do not backfill a decision with a result that has not been calculated.

| ID | Date | Decision | Status | Evidence / next check |
|---|---|---|---|---|
| D001 | 2026-11-07 | Working title and research question are those stated by the student for COM7203. They stay editable until the proposal slides are frozen. | Provisional | Student review of [project_charter.md](project_charter.md) |
| D002 | 2026-11-07 | The study is a historical case study for recruitment decision support. It does not claim causes, future potential, market value, or a production system. | Provisional | Re-read against the official brief (TO VERIFY) |
| D003 | 2026-11-07 | Phase 0 is scaffolding only: folders, charter, logs, checklist, data-source register, and `.gitignore`. No download, no player file, no metric program, no slides, and no paper. | Accepted | This repository at the Phase 0 review |
| D004 | 2026-11-07 | CRISP-DM is the proposed organising workflow, mapped to the internal phase plan in the charter. | Provisional | TO VERIFY that the module accepts this named process |
| D005 | 2026-11-07 | Repository layout follows the blueprint directory list. The blueprint file was moved from `planing/` to `planning/` so the folder name matches that list. The file was not copied. | Accepted | Path `planning/COM7203_Football_Project_Blueprint.md` |
| D006 | 2026-11-07 | Dataset is not selected. C1 Wyscout public events (2017/18) is the leading candidate. C2 StatsBomb Open Data is the fallback. Coverage, schema, minutes, cohort size, and licence are unknown until the original files are opened. | TO VERIFY | [../data/data_sources.md](../data/data_sources.md) acceptance gate |
| D007 | 2026-11-07 | Cohort rule (forwards aged 18–23, minimum minutes, one league or five) stays unset. Wyscout's broad forward label will not be treated as "central striker" without evidence from the files. | TO VERIFY | Phase 1 field audit |
| D008 | 2026-11-07 | Literature leads in the blueprint are unread pointers. No reference list is added in Phase 0. | Superseded | The matrix is D028. Two of the seven papers are still not fully read. |
| D009 | 2026-11-07 | Large raw and processed data, virtual environments, caches, and generated model artefacts are gitignored. Placeholder folders stay in git through `.gitkeep`. | Accepted | [.gitignore](../.gitignore) |
| D010 | 2026-11-07 | Git will not be committed or pushed until the student has reviewed the Phase 0 files. | Accepted | Student review. Still in force after Phase 1A: no commit was made. |
| D011 | 2026-11-07 | Phase 1A uses the Figshare collection *Soccer match event dataset*, version 5, DOI 10.6084/m9.figshare.c.4415000.v5, retrieved from the article download URLs. The Scientific Data paper cites collection v2. The download is not treated as identical to v2. | Accepted | [../data/provenance/wyscout_figshare_manifest.json](../data/provenance/wyscout_figshare_manifest.json) |
| D012 | 2026-11-07 | D006 is superseded for the pilot source. Metadata, matches, and the 2020 name maps were retrieved. `events.zip` was not retrieved in Phase 1A. No mirror was used. | Superseded | The "not retrieved" part is replaced by D019. The rest still stands. |
| D013 | 2026-11-07 | The England pilot is the competition named `English first division`, `wyId` 364, in `matches_England.json`: 380 matches, `seasonId` 181150, UTC dates 2017-08-11 to 2018-05-13. The file does not say "Premier League". | Accepted | [../docs/data_audit.md](../docs/data_audit.md) |
| D014 | 2026-11-07 | The cohort for the count of 39 is squad appearance plus `role.name == Forward` plus completed age 18–23 on 1 August 2017. `currentTeamId` is not the cohort rule. The age date stays a proposal: the same rule on the last England date gives 37. | Provisional | Audit cohort section |
| D015 | 2026-11-07 | Central strikers are not counted. Players have four broad roles. Lineups have no position. D007 remains open only for the final age cut and the minutes threshold. | Accepted | [../docs/data_dictionary.md](../docs/data_dictionary.md) |
| D016 | 2026-11-07 | Exact minutes are not claimed. Substitution minutes exist from 3 to 95. Stoppage length is not stored. `redCards` and `yellowCards` are not counts. Five England substitution lists are the string `null`. | Provisional | Strengthened by D021. Exact minutes are still not claimed. |
| D017 | 2026-11-07 | Expected goals and market value are not fields in the inspected files or name maps. The tag map contains `assist` and `keyPass`. Those tags were not counted in Phase 1A, because `events.zip` was not opened. | Superseded | The absence of expected goals and market value still stands. The tag counts are in D020. |
| D018 | 2026-11-07 | The research question is unchanged. The operational group for the England count is source-labelled forwards, not verified central strikers. | Accepted | [project_charter.md](project_charter.md) |
| D019 | 2026-11-07 | The student placed the original `events.zip`. Phase 1B verified 77,323,413 bytes and MD5 `7c20e8647e7eda58d7838a0c7b1ec6ab`, recorded SHA-256, and extracted only `events_England.json`. The archive was not modified and was not downloaded again. The other six members were not parsed. | Accepted | [../data/provenance/wyscout_figshare_manifest.json](../data/provenance/wyscout_figshare_manifest.json) |
| D020 | 2026-11-07 | England event frequencies may be counted from published labels: Shot, Pass, accurate and not-accurate passes, and Duel with its published subtypes. Goal, assist, and keyPass tags are reported with the event type. They are not adopted as a single goal, assist, or key-pass total. Expected goals and market value stay uncalculated. Player-level duels must exclude `playerId` 0. | Accepted | [../docs/data_audit.md](../docs/data_audit.md) Phase 1B |
| D021 | 2026-11-07 | Exact minutes and per-90 rates are still not claimed. The last `eventSec` in a half is a lower bound. The Whistle subevent is not the final whistle. Stored red and yellow numbers agree with card-tag times, including second yellows stored in the red field, but that is a card minute, not minutes played. | Accepted | Phase 1B playing-time section |
| D022 | 2026-11-07 | The provisional 39-player young-forward cohort splits into 30 players with at least one event and 9 bench-only players with none. The age rule in D014 stays provisional. | Accepted | `src/audit_england_events.py` |
| D023 | 2026-11-07 | Phase 1B stops after the England event audit. No rankings, dashboards, models, slides, commit, or push. The research question in D018 is unchanged. | Accepted | This log |
| D024 | 2026-11-10 | A narrower research question is proposed: published Wyscout frequencies, within-event ratios, and auditable visualisations for young forwards in the 2017/18 English first division, with exact playing time unavailable. The approved charter question is not replaced. | Provisional | [research_design_v1.md](research_design_v1.md). Needs student acceptance. |
| D025 | 2026-11-10 | The selected method is descriptive event frequencies and within-event ratios for the 30 on-pitch forwards, plus match counts as exposure context. Per-90 rates, PlayeRank, VAEP, expected goals, and rankings are not selected. | Provisional | [../docs/metrics_decisions.md](../docs/metrics_decisions.md) |
| D026 | 2026-11-10 | Six visual forms are planned and not drawn: count bars, a pass-ratio scatter, a small player comparison, shot-origin maps, pass maps, and a dashboard wireframe. No player statistic is invented for them. | Provisional | [../presentation/slide_storyboard.md](../presentation/slide_storyboard.md) |
| D027 | 2026-11-10 | `docs/assessment_briefs/` still had no official brief or template on 10 November 2026. The seven-slide storyboard follows the blueprint's record of the lecturer structure. | TO VERIFY | Moodle template |
| D028 | 2026-11-10 | Seven peer-reviewed sources are recorded with DOIs. Full texts were read for the data paper, PlayeRank, VAEP, Mackenzie and Cushion, and Altmann et al. O'Donoghue et al. and Perin et al. were not available in full and are cited only within what their open pages state. | Accepted | [../literature/literature_matrix.csv](../literature/literature_matrix.csv) |
| D029 | 2026-11-10 | Phase 2B builds a player-match participation row from lineup, bench, and substitution metadata for every England squad player. A substitution list stored as `null` makes the bench `unknown_bench`, not unused. Zero events do not cancel an on-pitch appearance. The table has 13,668 rows and reconciles with the seasonal cohort of 39, 30, and 9. It is the appearance source for a later feature table only after this review is accepted. | Provisional | [../docs/participation_validation.md](../docs/participation_validation.md) |
| D030 | 2026-11-10 | Valid exposure is a count of confirmed on-pitch appearances, confirmed unused rows, or matches with a confirmed appearance. Unknown rows are a third category. Exact minutes and per-90 rates remain uncalculated. | Accepted | [../docs/playing_time_methodology.md](../docs/playing_time_methodology.md) |

## Template for the next entry

```text
| D0xx | YYYY-MM-DD | What was decided, in one or two sentences. | Accepted / Provisional / TO VERIFY / Superseded | File, link, or check that supports it |
```
