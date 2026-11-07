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
| D008 | 2026-11-07 | Literature leads in the blueprint are unread pointers. No reference list is added in Phase 0. | TO VERIFY | Phase 1 literature matrix after the papers are read |
| D009 | 2026-11-07 | Large raw and processed data, virtual environments, caches, and generated model artefacts are gitignored. Placeholder folders stay in git through `.gitkeep`. | Accepted | [.gitignore](../.gitignore) |
| D010 | 2026-11-07 | Git will not be committed or pushed until the student has reviewed the Phase 0 files. | Accepted | Student review. Still in force after Phase 1A: no commit was made. |
| D011 | 2026-11-07 | Phase 1A uses the Figshare collection *Soccer match event dataset*, version 5, DOI 10.6084/m9.figshare.c.4415000.v5, retrieved from the article download URLs. The Scientific Data paper cites collection v2. The download is not treated as identical to v2. | Accepted | [../data/provenance/wyscout_figshare_manifest.json](../data/provenance/wyscout_figshare_manifest.json) |
| D012 | 2026-11-07 | D006 is superseded for the pilot source. Metadata, matches, and the 2020 name maps were retrieved. `events.zip` (77,323,413 bytes, one file for the Events article) was not retrieved. No mirror was used. | Accepted | [../data/data_sources.md](../data/data_sources.md) |
| D013 | 2026-11-07 | The England pilot is the competition named `English first division`, `wyId` 364, in `matches_England.json`: 380 matches, `seasonId` 181150, UTC dates 2017-08-11 to 2018-05-13. The file does not say "Premier League". | Accepted | [../docs/data_audit.md](../docs/data_audit.md) |
| D014 | 2026-11-07 | The cohort for the count of 39 is squad appearance plus `role.name == Forward` plus completed age 18–23 on 1 August 2017. `currentTeamId` is not the cohort rule. The age date stays a proposal: the same rule on the last England date gives 37. | Provisional | Audit cohort section |
| D015 | 2026-11-07 | Central strikers are not counted. Players have four broad roles. Lineups have no position. D007 remains open only for the final age cut and the minutes threshold. | Accepted | [../docs/data_dictionary.md](../docs/data_dictionary.md) |
| D016 | 2026-11-07 | Exact minutes are not claimed. Substitution minutes exist from 3 to 95. Stoppage length is not stored. `redCards` and `yellowCards` are not counts; a minute reading is inferred and not yet confirmed. Five England substitution lists are the string `null`. | Provisional | Audit playing-time section |
| D017 | 2026-11-07 | Expected goals and market value are not fields in the inspected files or name maps. The tag map contains `assist` and `keyPass`. Those tags were not counted in event records, because `events.zip` was not opened. | Accepted | `tags2name.csv` and the data dictionary |
| D018 | 2026-11-07 | The research question is unchanged. The operational group for the England count is source-labelled forwards, not verified central strikers. | Accepted | [project_charter.md](project_charter.md) |

## Template for the next entry

```text
| D0xx | YYYY-MM-DD | What was decided, in one or two sentences. | Accepted / Provisional / TO VERIFY / Superseded | File, link, or check that supports it |
```
