# COM7203 — Football Scouting Data Science Project
**Planning baseline v1.0 — 7 November 2026**

**Project status:** Phase 0 — scope and dataset feasibility. This is a working plan, not completed research or a finished assessment.

## 1. Assessment requirements (from the uploaded COM7203 briefs)

| Assessment | Weight | Deadline | Deliverable |
|---|---:|---|---|
| Assessment 1: Proposal presentation | 30% | 20 November 2026 (presentation in class week beginning 23 November) | 15-minute presentation + 5-minute Q&A (or recorded ~20 minutes), presentation slides, APA 7 references, disclosure/evidence of generative AI use |
| Assessment 2: Academic journal paper | 70% | 11 December 2026 | Full data science investigation, journal-paper template, ~4,000 words excluding abstract, references and appendices, AI-use disclosure/evidence |

Assessment 1 critically evaluates a *proposed* project; Assessment 2 implements and evaluates it, considering feedback. The university's Week 4 slides advise using original sources, not Kaggle repackages. Generative AI can support learning and planning, but submitted assessment work must reflect the student's own thinking and skills. Keep a dated AI-use record.

## 2. Working project charter (to validate)

**Provisional title:** Data-Driven Football Scouting: Identifying and Comparing Young Attacking Players Through Performance Analytics and Visualisation.

**Research question:** How can event-level football data and appropriate visualisations support the identification and comparison of young attacking players for recruitment decision support?

**Scope:** Historical retrospective case study using the 2017/18 seasons of five major European men's leagues (initial pilot: one league). Focus on players aged 18–23 at a defined date in that season and classified as forwards in source data. Do not assume Wyscout's broad `Forward` category identifies only central strikers. Set a defensible minimum minutes-played threshold after verifying the data.

**Stakeholders:** Recruitment analysts and football scouts at professional clubs; coaching and performance-analysis teams.

**Main objectives:**
1. Evaluate the suitability, completeness and biases of a source-level soccer event dataset.
2. Develop reproducible player-level performance features, with clear denominators (e.g., per 90 minutes) and careful positional selection.
3. Compare young attackers through descriptive statistics, at least three justified visualisations and (if supportable) a transparent composite profile/score.
4. Test sensitivity to playing-time thresholds, metric selection and ranking weights; compare at least one alternative analytical approach.
5. Explain limits and practical value to scouts, avoiding unsupported claims of causal effects, future potential, economic value or current recruitment suitability.

**Practical contribution:** An interpretable, documented proof-of-concept analytical pipeline that may later inform the feature-engineering/visualisation layer of ScoutMind AI. This coursework is NOT intended to deliver the full ScoutMind recommendation model, live data, player price estimates or a production platform.

## 3. Candidate datasets and decision gate

### Primary candidate: Wyscout public soccer match event dataset
- Primary dataset: https://figshare.com/collections/Soccer_match_event_dataset/4415000
- Data descriptor: Pappalardo, L., Cintia, P., Rossi, A., et al. (2019). *A public data set of spatio-temporal match events in soccer competitions*. Scientific Data, 6, 236. https://doi.org/10.1038/s41597-019-0247-7
- Provides events, players, teams, matches, and other metadata, including player date of birth and broad role; published under CC BY 4.0.
- Covers 2017/18 across five European national leagues and selected older international tournaments.
- Limitations: historical only; possible position grouping problems, playing-time reconstruction from lineups/substitutions, variation in opponent/league context; public dataset does not itself supply defensible 2026 market values, scouting judgments or future-career labels.

### Fallback / comparator: StatsBomb Open Data
- Repository: https://github.com/hudl/open-data
- Event, match, lineup, competition/season data for selected competitions.
- Must inspect availability and season coverage for a coherent comparable cohort. Follow its source attribution and logo requirements for published results.

### Dataset acceptance checklist — MUST COMPLETE BEFORE SLIDES ARE FINALIZED
- [ ] Download original source files directly from provider/research archive.
- [ ] Record provider, download date, version, license and citations.
- [ ] Verify player metadata (birth date, role), match links, event schema and competition/season labels.
- [ ] Verify method for computing reliable minutes played, including substitutions.
- [ ] Count eligible forwards aged 18–23 at an explicitly defined reference date.
- [ ] Check missing values, duplicated IDs, impossible events and consistency of event codes.
- [ ] Assess whether chosen candidate indicators are genuinely observable in the data.
- [ ] If multi-league comparison is inappropriate or too difficult, restrict to one league with transparent justification.

**Scope fallback:** If minutes or forward roles cannot be determined reliably, switch the analytic question to descriptive attacking event profiles for a fixed, clearly documented player cohort, not an unsupported across-league ranking.

## 4. Proposed analyses (subject to data audit)

- Population and data coverage: clubs, matches, players, position/age profile, minutes and event completeness.
- Player features: shots and shot outcomes per 90; pass completion, attacking-third passes and other event-derived contributions where source definitions support them. Document each calculation; avoid inventing assists/xG/market values.
- Normalisation and fairness: per-90 indicators, minimum playing-time filter, within-position comparison; acknowledge pace, opponent strength, tactical role and league context.
- Visualisations: player metric distributions; scatter/bubble comparison of two attacking dimensions; shot-location or event-location map; selected-player radar or aligned bar comparison (with scale caveat); optional interactive Power BI scouting profile dashboard.
- Analytical approaches: descriptive analysis first, transparent weighted profile/score second **only if justified**; optional unsupervised clustering as a comparison/extension, not a required deliverable.
- Validation/evaluation: sensitivity to minutes threshold and metric weights; compare shortlists under alternative rankings; study missingness and outliers; explicitly avoid presenting any score as proven prediction of ability.

## 5. Tools and responsibilities

- **Cursor (Plan mode):** challenge scope, plan steps, inspect code/results, suggest tests; not a substitute for the student's critical judgement.
- **Cursor (Agent mode):** scaffold project folders, create scripts after we approve analytical definitions, run basic tests and help document reproducibility. Review all edits and outputs.
- **Python:** pandas, numpy, matplotlib/seaborn or plotly, Jupyter; start with compatible 3.12/3.13 interpreter if convenient (3.15 may have ecosystem compatibility problems).
- **Power BI:** create the stakeholder dashboard if the cleaned player summary supports it.
- **Git/GitHub:** helpful for versioning and tracking provenance; not explicitly a mandatory COM7203 requirement.
- **Word / PowerPoint:** use the university-provided templates for the actual assessed work.

### Proposed directory structure

```text
COM7203-Football-Scouting/
├── README.md
├── planning/
│   ├── project_charter.md
│   ├── decisions_log.md
│   ├── assessment_checklist.md
│   └── ai_usage_log.md
├── literature/
│   └── literature_matrix.csv
├── data/
│   ├── raw/                 # original data, never modified; large files gitignored
│   ├── processed/           # generated, never manually patched
│   ├── data_sources.md
│   └── data_dictionary.md
├── notebooks/               # exploration with explanatory notes
├── src/                     # cleaning and feature generation
├── tests/                   # data and code validation
├── visuals/                 # exported figures
├── powerbi/                 # reports and dashboard exports
├── presentation/            # Assessment 1 slides and notes
├── paper/                   # Assessment 2 journal paper
├── evidence/                # cited appendices / AI usage evidence
└── requirements.txt
```

## 6. Time plan (targets, not university deadlines)

| Target dates | Phase | Output / exit condition |
|---|---|---|
| 7–8 Nov | Phase 0: scope and setup | Confirm charter; create folders; evaluate dataset download and fields |
| 9–11 Nov | Phase 1: data feasibility + literature | Dataset audit, data dictionary, literature matrix with verified sources |
| 12–14 Nov | Phase 2: methodological design | Explain comparisons, CRISP-DM method, alternative methods, ethical/legal concerns; visualisation mockups |
| 15–19 Nov | Phase 3: Presentation preparation | Seven content slides + APA-7 reference slide; speaker notes; timed practice; Q&A; AI disclosure |
| 20 Nov | Assessment 1 submit | Upload slides before Moodle deadline; live presentation in following week or recording as allowed |
| 21 Nov–2 Dec | Phase 4: implementation | Reproducible analysis, meaningful plots/dashboard, tests and evaluation |
| 3–7 Dec | Phase 5: journal paper | ~4,000-word paper through lecturer's template; evidence-based interpretations and limits |
| 8–10 Dec | Phase 6: final checks | Proofread, verify citations/results/figures, log AI use, appendices, formatting and upload |
| 11 Dec | Assessment 2 deadline | Final university deadline |

## 7. Assessment 1 structure from lecturer template

1. Problem context, one clear research question, stakeholders.
2. Literature review and critical evaluation (2–4 core sources plus wider evidence where appropriate).
3. Data source and dataset evaluation (coverage, available variables, quality and risks).
4. Proposed methodology, analytical alternatives and justifications.
5. Proposed visualisations and dashboard design; what questions each chart answers.
6. Ethics, law (including licensing and privacy), practical limitations.
7. Expected outcomes, usefulness to stakeholders, conclusion.
8. References in APA 7 and AI-use disclosure/evidence as instructed.

## 8. Initial literature leads (to be read critically, not merely cited)

1. Pappalardo, L., Cintia, P., Rossi, A., et al. (2019). *A public data set of spatio-temporal match events in soccer competitions*. *Scientific Data, 6*, 236. https://doi.org/10.1038/s41597-019-0247-7 — primary dataset description, coverage, methodology, provenance and limitations.
2. Pappalardo, L., Cintia, P., Ferragina, P., et al. (2019). *PlayeRank: Data-driven performance evaluation and player ranking in soccer via a machine learning approach*. *ACM Transactions on Intelligent Systems and Technology, 10*(5), Article 59. https://doi.org/10.1145/3343172 — role-aware ranking framework; compare to transparent baseline but do not claim to reproduce its model.
3. Add independently verified recent work on multi-dimensional player profiling, meaningful visual comparisons, and context/selection bias; record both strengths and weaknesses in the literature matrix.

## 9. Academic integrity / quality gates

- Follow the exact LTU presentation and journal templates.
- Log use of ChatGPT/Cursor and retain dated evidence for the required disclosure; independently verify every source and statistic.
- Do not submit machine-written research claims without reviewing and making them your own.
- Use official or original data; never invent player attributes, xG, fees, results, citations or validation scores.
- Explain every indicator's source, units, limitations and calculation.
- Keep performance **association** distinct from causation, future potential or financial valuation.
- Meet all pass requirements before optional advanced ML features.

## 10. Immediate next steps

**Step 1:** Confirm this working charter and whether focus is young forwards broadly (recommended) or central strikers only (likely harder to identify reliably).

**Step 2:** Use Cursor in Agent mode for **scaffolding only**, not automated dataset scraping or full implementation. Create directories, README, project charter, decisions/AI logs and `.gitignore`; keep raw-data directories empty. Initialise Git and make an initial planning commit once reviewed.

**Step 3:** Perform a small **raw-data feasibility audit**: download player metadata and one league's match/event files from the original source; document exact schemas and check whether minutes can be reconstructed reliably. Do not run ranking/ML until this checkpoint passes.

**Step 4:** Turn the validated data and research into the lecturer's suggested Assessment 1 structure.
