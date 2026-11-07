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
| D010 | 2026-11-07 | Git will not be committed or pushed until the student has reviewed the Phase 0 files. | Accepted | Student review |

## Template for the next entry

```text
| D0xx | YYYY-MM-DD | What was decided, in one or two sentences. | Accepted / Provisional / TO VERIFY / Superseded | File, link, or check that supports it |
```
