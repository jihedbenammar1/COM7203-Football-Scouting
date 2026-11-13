# COM7203 — Data-Driven Football Scouting

**Module:** COM7203, MSc Data Science and Visualisation, Leeds Trinity University
**Student:** Jihed
**Status:** Phase 3B profile comparison written on 13 November 2026. England events remain the only parsed league. The approved research question and the 39-player provisional cohort are unchanged. D014, D024, D025, and D029 stay Provisional. The seven unused rows with events stay quarantined.
**Audit:** [docs/data_audit.md](docs/data_audit.md)
**Working reference:** [planning/COM7203_Football_Project_Blueprint.md](planning/COM7203_Football_Project_Blueprint.md)

This repository holds the planning and, later, the reproducible analysis for a historical case study. Phase 0 creates the folder layout and working documents. It does not contain match data, player statistics, figures, slides, or a journal paper.

## Working title

Data-Driven Football Scouting: Identifying and Comparing Young Attacking Players Through Performance Analytics and Visualisation.

## Research question

How can event-level football data and appropriate visualisations support the identification and comparison of young attacking players for recruitment decision support?

## Phase 1B result

The Figshare collection *Soccer match event dataset* (version 5) is the pilot source. The England file is the competition named **English first division** (`wyId` 364): 380 matches from 11 August 2017 to 13 May 2018 UTC. `events_England.json` has **643,150** events. Under the proposed rule — squad appearance, source role `Forward`, completed age 18–23 on 1 August 2017 — there are **39** players: 30 with at least one event and 9 bench-only players with none. Central strikers cannot be counted. Exact minutes and per-90 rates are still not justified.

The research question is unchanged. A proposed narrower wording is in [planning/research_design_v1.md](planning/research_design_v1.md) and is not adopted. The participation rules and their limits are in [docs/playing_time_methodology.md](docs/playing_time_methodology.md). Checksums remain in the audit note and [data/provenance/wyscout_figshare_manifest.json](data/provenance/wyscout_figshare_manifest.json).

## Phase 2C result

`src/build_player_features.py` builds 13,668 player-match rows from the Phase 2B appearances and the England events. Season rows sum confirmed on-pitch counts only. All 39 provisional young forwards remain in the cohort file: 30 with on-pitch exposure and 9 without. Ratios with a zero denominator are blank. Minutes and per-90 rates are not calculated. The definitions are in [docs/metrics_specification.md](docs/metrics_specification.md), and the reconciliation is in [docs/feature_validation.md](docs/feature_validation.md).

## Phase 3A result

`src/exploratory_analysis.py` describes the 39 provisional forwards and writes nine figures under `visuals/`. Shot totals track confirmed appearances. The accurate-pass tag ratio is blank for ten players, including nine with no confirmed appearance. Screens at 1, 5, and 15 appearances are sensitivity labels, not a sample-size rule. The 82 events on seven unused-substitute rows are written up in [docs/participation_event_conflicts.md](docs/participation_event_conflicts.md) and were not used to change anyone's status. The limits are in [docs/statistical_limitations.md](docs/statistical_limitations.md).

## Phase 3B result

`src/compare_appearance_profiles.py` compares the same 39 players on all confirmed appearances and on starts only. The all-confirmed pool remains 440 appearances and 5,027/6,450. The starts-only pool is 220 appearances and 3,996/5,101. Leave-one-out pass accuracy, the five-percentage-point reporting threshold, and the cases with too little evidence are in [docs/phase3b_profile_comparison.md](docs/phase3b_profile_comparison.md). Appearances stay row counts. No per-90 rate and no ranking were produced.

## Working scope

Provisional historical case study of young attacking players in the 2017/18 European men's league seasons. The intended contribution is an interpretable, documented proof of concept for recruitment decision support: data-quality checks, player-level performance features with clear denominators, justified comparisons, and visualisations a scout can read.

The coursework is a case study. It is not a live scouting service, a player-valuation model, or a production recommendation system. Any later link to a wider ScoutMind idea stays outside this assessment.

These choices stay open after the metadata audit:

- England event counts are in hand. StatsBomb remains unused. The other leagues in `events.zip` were not parsed.
- The counted group is source-labelled forwards. A narrower striker group is not identifiable in these files.
- Age reference date, playing-time threshold, and one league versus several leagues.
- Which event-derived indicators are actually observable.
- Whether a composite profile is justified after a descriptive analysis.

Open points are listed in the [project charter](planning/project_charter.md) and marked **TO VERIFY**.

## Deadlines

| Assessment | Deliverable | Deadline |
|---|---|---|
| Assessment 1 | Proposal presentation | 20 November 2026 |
| Assessment 2 | Academic journal paper | 11 December 2026 |

Weights, presentation length, word count, templates, and the in-class presentation week are recorded in the blueprint from the module briefs. Confirm them against the official briefs and lecturer templates before drafting slides or the paper. See [planning/assessment_checklist.md](planning/assessment_checklist.md).

## Proposed workflow (CRISP-DM)

CRISP-DM is the organising frame for the work. Whether the module expects this named process is **TO VERIFY** against lecturer guidance. Phase dates are internal targets from the blueprint, not extra university deadlines.

| CRISP-DM phase | What it means in this project | Target | Exit condition |
|---|---|---|---|
| Business understanding | Research question, stakeholders, scope, and what a useful scouting comparison would show | 7–14 Nov (Phases 0–2) | Charter agreed; question stable enough to audit data |
| Data understanding | Original-source download, schema, cohort counts, minutes, missingness, licence | 9–11 Nov (Phase 1) | Dataset acceptance checklist passed or scope reduced |
| Data preparation | Reproducible cleaning and player-level features, written down before use | 21 Nov–2 Dec (Phase 4) | Code creates processed tables from raw files without hand edits |
| Modeling | Descriptive comparison first. A transparent score or a second method only if the data support it | Phase 4 | Method justified in writing; no claim of prediction or causation |
| Evaluation | Sensitivity to thresholds, metric choice, and alternative views; limits stated | Phase 4–5 | At least one alternative comparison; limits written for scouts |
| Deployment | Figures and, if the summary table supports it, a Power BI view for stakeholders | Phase 4–5 | Outputs traceable to code and cited data. This is a coursework prototype, not an operational system |

Assessment 1 (proposal) presents the plan through Business and Data understanding and the proposed method. Assessment 2 carries out preparation, analysis, evaluation, and the written interpretation.

## Repository layout

```text
COM7203-Football-Scouting/
├── README.md
├── .gitignore
├── planning/          # charter, decisions, assessment checklist, AI log, blueprint
├── docs/              # data audit, data dictionary; assessment briefs folder is empty
├── literature/        # empty until sources are read
├── data/
│   ├── raw/wyscout/   # original downloads; gitignored
│   ├── processed/     # script output; gitignored
│   ├── provenance/    # tracked checksum manifest
│   └── data_sources.md
├── notebooks/         # exploration, with notes, after the data audit
├── src/               # cleaning and features, after definitions are agreed
├── tests/             # checks on data and code
├── visuals/           # exported figures
├── powerbi/           # dashboard files if a summary table exists
├── presentation/      # Assessment 1, using the university template
├── paper/             # Assessment 2, using the university template
└── evidence/          # AI-use exports and cited appendices
```

Raw datasets and `data/processed/` are ignored by Git. The provenance manifest is tracked. `src/audit_wyscout.py` and `tests/test_data_audit.py` are the Phase 1A checks. Notebooks, visuals, slides, and the paper are still empty.

## How to continue

1. Read [docs/phase3b_profile_comparison.md](docs/phase3b_profile_comparison.md) after [docs/exploratory_analysis.md](docs/exploratory_analysis.md). The research question and the provisional cohort are unchanged.
2. Accept or reject decision D029. The feature build used the participation table under instruction and did not mark that decision accepted.
3. Read [planning/research_design_v1.md](planning/research_design_v1.md) and accept or reject the proposed question.
4. Confirm the official assessment brief and templates. `docs/assessment_briefs/` contained no files on 10 November 2026.
5. Read the two papers marked as not fully available before citing them beyond the reading notes.
6. Keep the age rule provisional until you accept it in the decisions log.
7. Add a dated entry to [planning/ai_usage_log.md](planning/ai_usage_log.md) whenever a generative tool is used.

The audit uses the Python standard library only. It was run with Python 3.15.0 and Python 3.10.2. No virtual environment was created.

## Academic integrity

Submitted work must show your own reasoning and skills. Planning support from Cursor is logged. Do not treat draft sentences in this repository as text ready to submit. Do not invent player attributes, expected-goals values, fees, results, citations, or validation scores. Read each source yourself before citing it. Keep performance association separate from causation, future potential, and financial value.

The data-descriptor paper and the PlayeRank paper were read for the literature notes. O'Donoghue et al. (2012) and Perin et al. (2018) were not available in full. See [literature/reading_notes.md](literature/reading_notes.md).
