# COM7203 — Data-Driven Football Scouting

**Module:** COM7203, MSc Data Science and Visualisation, Leeds Trinity University  
**Student:** Jihed  
**Status:** Phase 0 — project scaffolding only (7 November 2026)  
**Working reference:** [planning/COM7203_Football_Project_Blueprint.md](planning/COM7203_Football_Project_Blueprint.md)

This repository holds the planning and, later, the reproducible analysis for a historical case study. Phase 0 creates the folder layout and working documents. It does not contain match data, player statistics, figures, slides, or a journal paper.

## Working title

Data-Driven Football Scouting: Identifying and Comparing Young Attacking Players Through Performance Analytics and Visualisation.

## Research question

How can event-level football data and appropriate visualisations support the identification and comparison of young attacking players for recruitment decision support?

## Working scope

Provisional historical case study of young attacking players in the 2017/18 European men's league seasons. The intended contribution is an interpretable, documented proof of concept for recruitment decision support: data-quality checks, player-level performance features with clear denominators, justified comparisons, and visualisations a scout can read.

The coursework is a case study. It is not a live scouting service, a player-valuation model, or a production recommendation system. Any later link to a wider ScoutMind idea stays outside this assessment.

These choices are **provisional** until the data audit in Phase 1:

- Source dataset (Wyscout public event data is the leading candidate; StatsBomb Open Data is a fallback).
- Whether the cohort is broad forwards or a narrower striker group.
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
├── literature/        # empty until sources are read in Phase 1
├── data/
│   ├── raw/           # future original downloads; gitignored except .gitkeep
│   ├── processed/     # future generated tables; gitignored except .gitkeep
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

`literature/`, `notebooks/`, `src/`, `tests/`, `visuals/`, `powerbi/`, `presentation/`, `paper/`, and `evidence/` contain only placeholders. Processed results and raw datasets are ignored by git so large files are not committed by mistake.

## How to continue

1. Read the charter and mark any scope change in [planning/decisions_log.md](planning/decisions_log.md).
2. Confirm the official assessment brief, templates, and generative-AI rules on Moodle.
3. Only then download original data into `data/raw/` and record provider, date, version, licence, and file names in [data/data_sources.md](data/data_sources.md).
4. Inspect the real schema before naming metrics or writing feature code.
5. Add a dated entry to [planning/ai_usage_log.md](planning/ai_usage_log.md) whenever a generative tool is used, and keep exports in `evidence/`.

Python 3.12 or 3.13 is the proposed interpreter. Package versions will be pinned in a requirements file when the analysis stack is chosen. No virtual environment is created in Phase 0.

## Academic integrity

Submitted work must show your own reasoning and skills. Planning support from Cursor is logged. Do not treat draft sentences in this repository as text ready to submit. Do not invent player attributes, expected-goals values, fees, results, citations, or validation scores. Read each source yourself before citing it. Keep performance association separate from causation, future potential, and financial value.

The two literature leads named in the blueprint (Pappalardo et al., 2019, data descriptor; Pappalardo et al., 2019, PlayeRank) are starting points only. They are **TO VERIFY** by reading the papers. No further references are listed until they have been read.
