# Data sources

**Status:** No files have been downloaded or scraped.  
**Date:** 7 November 2026  
**Related:** [../planning/project_charter.md](../planning/project_charter.md) (decision D006), [../planning/decisions_log.md](../planning/decisions_log.md)

`data/raw/` is for original provider files and must stay unmodified. `data/processed/` is for tables produced by code. Both directories are gitignored except `.gitkeep`. This register is the place to record what was obtained, when, and under which licence.

Schemas, column names, and metric formulas are intentionally absent. They will be written only after the files are opened, in a future `data/data_dictionary.md`.

## Candidates

Both rows restate leads from the planning blueprint. They are **TO VERIFY**. Neither source is selected.

### C1 — Wyscout public soccer match event dataset (leading candidate)

| Field | Recorded from the blueprint | Check |
|---|---|---|
| Status | Not selected | TO VERIFY |
| Collection page | https://figshare.com/collections/Soccer_match_event_dataset/4415000 | Open the page; record the version you actually download |
| Data descriptor | Pappalardo, L., Cintia, P., Rossi, A., et al. (2019). A public data set of spatio-temporal match events in soccer competitions. *Scientific Data, 6*, 236. https://doi.org/10.1038/s41597-019-0247-7 | Read the paper before citing it |
| Licence named in the blueprint | CC BY 4.0 | TO VERIFY on the provider page at download |
| Coverage named in the blueprint | 2017/18, five European national leagues, plus selected international tournaments; events, players, teams, matches; birth date and a broad role | TO VERIFY from the files |
| Known limits named in the blueprint | Historical only; position groups may be broad; minutes may need rebuilding from lineups and substitutions; league and opponent context differ; no 2026 market values or scouting labels | Confirm during the audit |

### C2 — StatsBomb Open Data (fallback)

| Field | Recorded from the blueprint | Check |
|---|---|---|
| Status | Not selected | TO VERIFY |
| Repository | https://github.com/hudl/open-data | TO VERIFY season coverage for a comparable cohort |
| Licence and attribution | Not yet read | TO VERIFY, including any logo rules, before a figure is published |

## Provenance log

Fill one row per download. Leave this table empty until that day.

| Source ID | Retrieved (date) | File names | Version or DOI | Licence as stated on that date | Location under `data/raw/` | Notes |
|---|---|---|---|---|---|---|
| — | — | — | — | — | — | No download in Phase 0 |

## Acceptance gate

Complete this before Assessment 1 slides are treated as final. A duplicate checkbox list is in [../planning/assessment_checklist.md](../planning/assessment_checklist.md).

- [ ] Files come from the provider or the research archive, not a repackage.
- [ ] Provider, download date, version, licence, and citation are filled in above.
- [ ] Player birth date, role, match identifiers, event schema, and competition labels have been inspected.
- [ ] A written method exists for minutes played, including substitutions.
- [ ] Eligible forwards aged 18–23 are counted on a stated reference date.
- [ ] Missing values, duplicate IDs, impossible events, and event codes have been checked.
- [ ] Every proposed indicator is present in the data. Indicators that are absent (for example expected goals or transfer fees, if the files do not contain them) are dropped.
- [ ] Multi-league comparison is either justified or replaced by a one-league study.

## Phase 1 note

The blueprint's next data step is a small feasibility audit: player metadata and one league's match and event files, then a stop before any ranking. Record that download in the provenance log on the day it happens.
