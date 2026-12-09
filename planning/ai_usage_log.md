# Generative AI Usage Log

**Module:** COM7203 — Data Science and Visualisation  
**Institution:** Leeds Trinity University  
**Project:** COM7203-Football-Scouting  
**Dataset:** Wyscout 2017/18 English first-division event data  
**Development record:** AI001–AI008 (7–13 November 2026), followed by manuscript support (4–8 December 2026)  
**Repository milestone:** [`dbb37a25ce9ae34fc25b11391c311ca39fccd0e2`](https://github.com/jihedbenammar1/COM7203-Football-Scouting/commit/dbb37a25ce9ae34fc25b11391c311ca39fccd0e2)

## Purpose and scope of AI assistance

I used Cursor Agent and ChatGPT as assistance tools during development and preparation of this assessment. Cursor Agent (Grok 4.7, Agent mode) assisted with repository scaffolding, draft implementations of Python scripts, unit-test scaffolding, plotting code, and supporting technical documentation. ChatGPT assisted during manuscript preparation with structure, substantive draft wording, clarity, figure presentation, reference formatting, and final document formatting.

**This record does not describe the use as proofreading-only.** ChatGPT contributed to drafting and revising substantive parts of the manuscript, as detailed below. Cursor Agent also generated draft implementations of analysis scripts, not just generic boilerplate. These contributions are recorded so that the extent of assistance is clear.

The tools did not make the final research decisions on my behalf. I retained responsibility for the research question, scope, interpretation, decision status, treatment of data-quality conflicts, and final claims. I ran the project scripts and tests locally and checked the empirical results against their Python outputs before using them in the report. AI-generated code, text, or visualisation suggestions were treated as drafts to inspect and verify, not as evidence by themselves.

## Chronological development log

### AI001 — 7 November 2026
**Tool:** Cursor Agent (Grok 4.7), Agent mode  
**Checkpoint:** Phase 0 — repository and planning scaffolding

**AI assistance**
- Created the initial repository folder structure and `.gitignore`.
- Drafted the initial `README.md`, `planning/project_charter.md`, `planning/decisions_log.md`, `planning/assessment_checklist.md`, `planning/ai_usage_log.md`, and `data/data_sources.md`.
- Moved the existing project blueprint from `planing/` to `planning/` so the folder matched the planned repository structure.

**My work and decisions**
- I supplied the project context and the intended football-scouting research direction.
- I retained responsibility for the research question and the scope to be tested against the source data.
- This was a planning checkpoint: no player-level analysis, figures, or empirical conclusions were produced at this stage.

### AI002 — 7 November 2026
**Tool:** Cursor Agent (Grok 4.7), Agent mode  
**Checkpoint:** Phase 1A — source and metadata audit

**AI assistance**
- Retrieved the Figshare API records and the *Scientific Data* article information for the Wyscout collection.
- Downloaded six original metadata and reference files into `data/raw/wyscout/`; `events.zip` was not downloaded during this checkpoint.
- Drafted and ran `src/audit_wyscout.py` and `tests/test_data_audit.py`.
- Drafted the provenance manifest, data audit and dictionary notes, and updates to the source register and planning documents.

**My work and decisions**
- I kept the project tied to the original Wyscout/Figshare source rather than substituting a third-party repackaged dataset.
- I treated this as a metadata and source-feasibility audit, not as a completed player-performance analysis.
- Cohort and playing-time decisions remained open until the event and participation data could be checked.

### AI003 — 7 November 2026
**Tool:** Cursor Agent (Grok 4.7), Agent mode  
**Checkpoint:** Phase 1B — England event audit

**AI assistance**
- The original `events.zip` had been placed in the project by me. Cursor Agent checked its recorded size (77,323,413 bytes), MD5 checksum (`7c20e8647e7eda58d7838a0c7b1ec6ab`) and SHA-256, then extracted only `events_England.json`.
- Drafted and ran `src/audit_england_events.py` and `tests/test_england_events.py), and prepared the corresponding audit, data-dictionary, provenance, and decision-log updates.

**Empirical audit outputs**
- 380 English first-division matches.
- 643,150 England event records.
- A provisional cohort of 39 source-labelled forwards aged 18–23 on 1 August 2017: 30 with at least one event and 9 bench-only players with no event.
- The test suite had reached 17 passing tests by the Phase 1B checkpoint.

**My work and decisions**
- I kept the analysis to the English first division and did not parse the other league files in the archive.
- I retained the source role label `Forward`; I did not relabel the cohort as central strikers.
- I kept the age convention provisional and did not claim exact minutes played or per-90 rates, because the available event and substitution fields did not support those claims.

### AI004 — 10 November 2026
**Tool:** Cursor Agent (Grok 4.7), Agent mode  
**Checkpoint:** Phase 2A — literature and methodology planning

**AI assistance**
- Searched publisher and DOI pages and organised a seven-source literature review.
- Drafted `literature/search_strategy.md`, `literature/literature_matrix.csv`, `literature/reading_notes.md`, `planning/research_design_v1.md`, `docs/metrics_decisions.md`, and `presentation/slide_storyboard.md`.
- Suggested descriptive indicators, match appearances as exposure context, and possible visual forms. No player statistics or figures were calculated at this checkpoint.

**My work and decisions**
- I retained the approved research question rather than replacing it with a narrower proposed version.
- I chose to keep the analysis descriptive and to avoid unsupported per-90 comparisons, rankings, or predictive claims.
- I checked the available literature. Where a full text was unavailable, I limited the use of that source to what could be verified from its accessible publication information.

### AI005 — 10 November 2026
**Tool:** Cursor Agent (Grok 4.7), Agent mode  
**Checkpoint:** Phase 2B — player-match participation table

**AI assistance**
- Generated the draft implementation `src/build_player_participation.py` and test scaffolding in `tests/test_player_participation.py`.
- Drafted the participation validation, playing-time note, quality-review material, and rubric mapping.

**Empirical and test checkpoint**
- The participation table contained 13,668 player-match rows.
- The local test suite reached 29 passing tests.

**My work and decisions**
- I retained a distinction between confirmed on-pitch appearances, confirmed unused substitutes, and uncertain participation rows.
- I kept appearance decision D029 **Provisional**. A row's event count was not treated as proof that a player had appeared, and a zero-event row was not treated as proof that a player had not appeared.
- I did not accept D029 simply because the generated table reconciled numerically; it required scrutiny of the underlying lineup, bench, and substitution evidence.

### AI006 — 10 November 2026
**Tool:** Cursor Agent (Grok 4.7), Agent mode  
**Checkpoint:** Phase 2C — player-match and player-season features

**AI assistance**
- Generated the draft implementation `src/build_player_features.py` and `tests/test_player_features.py`.
- Drafted the feature specification, validation note, and engineering note.
- The script used the Phase 2B participation table as instructed and kept zero-denominator ratios blank.

**Empirical and test checkpoint**
- The player-match feature table contained 13,668 rows.
- The player-season output contained 603 rows.
- The England event totals were reconciled against the audited source data.
- The local test suite reached 42 passing tests.

**My work and decisions**
- I kept D029 Provisional; using its table as an input did not mean that I had accepted the underlying appearance rule.
- Seven rows labelled `unused_substitute` contained 82 events. Those events were flagged and excluded from confirmed on-pitch season totals.
- I did not change the raw participation labels, infer minutes from event timestamps, or calculate per-90 rates.

### AI007 — 10 November 2026
**Tool:** Cursor Agent (Grok 4.7), Agent mode  
**Checkpoint:** Phase 3A — exploratory analysis, plotting, and participation-conflict review

**AI assistance**
- Generated the draft analysis implementation `src/exploratory_analysis.py`, its test scaffolding, and nine Matplotlib figures under `visuals/`.
- Drafted the exploratory-analysis and statistical-limitations notes.
- Helped inspect and document the seven unused-substitute rows containing 82 events.

**My work and decisions**
- I manually reviewed the seven contradictory rows against the lineup, bench, substitution-list, and same-match event information.
- The records did not establish which of the conflicting source records was wrong. I therefore retained the original participation labels and quarantined all 82 events from confirmed on-pitch season totals. I did not edit the raw Wyscout source or reclassify any of the seven players as having appeared.
- I kept D029 **Provisional** after the edge-case review because the contradictions did not provide enough independent evidence to accept a changed classification rule.
- I checked the figures and reported counts against the Python analysis outputs. The appearance screens were treated as sensitivity descriptions, not as eligibility rules or player rankings.
- The local test suite reached 49 passing tests by the Phase 3A review.

### AI008 — 13 November 2026
**Tool:** Cursor Agent (Grok 4.7), Agent mode  
**Checkpoint:** Phase 3B — confirmed-appearance and starts-only comparison

**AI assistance**
- Generated the draft implementation `src/compare_appearance_profiles.py`, test scaffolding in `tests/test_appearance_profiles.py`, and `docs/phase3b_profile_comparison.md`.
- Helped implement the leave-one-match-out comparison and the five-percentage-point reporting label.

**Empirical outputs**
- All confirmed appearances: 440 appearances, 6,450 pass attempts, and 5,027 accurate-tag passes; pooled pass accuracy 0.779380.
- Starts only: 220 appearances, 5,101 pass attempts, and 3,996 accurate-tag passes; pooled pass accuracy 0.783376.
- The starts-only pool was treated as a subset of the all-confirmed pool. Ratios with zero denominators remained undefined; no per-90 rate or player ranking was produced.

**My work and verification**
- I ran the complete test suite locally on 13 November 2026 and verified that all **56 unit tests passed**.
- I checked the empirical counts and ratios directly against my Python outputs before using them in the project report.
- I retained the five-percentage-point value as a reporting threshold for describing sensitivity, not as a statistical-significance test or a measure of player quality.
- The repository milestone is commit [`dbb37a25ce9ae34fc25b11391c311ca39fccd0e2`](https://github.com/jihedbenammar1/COM7203-Football-Scouting/commit/dbb37a25ce9ae34fc25b11391c311ca39fccd0e2). Its commit metadata records Cursor as a co-author.

## Manuscript drafting and formatting support — 4–8 December 2026

**Tool:** ChatGPT

ChatGPT was used during preparation of the Assessment 2 manuscript. Its contribution went beyond spelling checks: it helped organise the manuscript and generated or revised substantive draft passages. The work included:

- Structuring and drafting material for the literature review, methodology, discussion, conclusions, and practical recommendations.
- Improving clarity, transitions, academic tone, and consistency across sections.
- Helping prepare the AI-use appendix and supporting explanatory text.
- Assisting with the presentation and placement of figures, including an additional player-coverage visual based on the project's existing analytical outputs.
- Checking APA 7 reference formatting and consistency, including corrections to the CRISP-DM and Microsoft references and removal of an unused reference.
- Formatting the Word manuscript against the required academic layout and checking the rendered document for pagination and layout issues.

**My work and verification**
- I supplied the project context, repository findings, analytical outputs, and the decisions that bounded the claims in the paper.
- I checked empirical statements, tables, and figure values against the Python outputs and project documentation. I retained the limitations on the cohort, exposure, event definitions, and the unresolved appearance rule.
- I reviewed the cited sources and reference details rather than treating AI-suggested references as verified automatically.
- I made the final decisions about which findings and recommendations to retain and remained responsible for the submitted paper.

The final clean manuscript prepared on 8 December was approximately 4,019 words and contained three figures, two tables, and two appendices. This describes the document produced with AI assistance; it does not imply that ChatGPT independently collected the Wyscout data or made the project's analytical decisions.

## Student-led analytical decisions and verification summary

The following decisions and checks remained my responsibility:

1. Retaining the approved research question and the 2017/18 English first-division scope.
2. Keeping the cohort defined by the source's broad `Forward` label rather than claiming that the data identified central strikers.
3. Keeping D029 Provisional when the participation evidence did not resolve the contradictory rows.
4. Manually checking the seven contradictory unused-substitute rows and quarantining their 82 events without altering raw source participation labels.
5. Rejecting unsupported exact-minute, per-90, ranking, prediction, and player-valuation claims.
6. Running and verifying all 56 unit tests locally on 13 November 2026.
7. Checking empirical counts, ratios, tables, and figure values directly against the Python outputs before using them in the manuscript.

## Reproducibility and supporting project records

The relevant code, tests, analysis notes, and repository history are available in the project:

- [Phase 1 data audit](../docs/data_audit.md)
- [Participation validation](../docs/participation_validation.md)
- [Participation and event conflicts](../docs/participation_event_conflicts.md)
- [Feature validation](../docs/feature_validation.md)
- [Exploratory analysis](../docs/exploratory_analysis.md)
- [Phase 3B profile comparison](../docs/phase3b_profile_comparison.md)
- [Decisions log](decisions_log.md)
- [Phase 2B commit](https://github.com/jihedbenammar1/COM7203-Football-Scouting/commit/d5c88816f6be52ac919242a884ba3ba55848a452)
- [Phase 2C commit](https://github.com/jihedbenammar1/COM7203-Football-Scouting/commit/bc03be35a5f774055829dd0258accd8c53f2e27d)
- [Phase 3A commit](https://github.com/jihedbenammar1/COM7203-Football-Scouting/commit/55df61cfb4b111a037df46db2f165787df16200d)
- [Phase 3B commit](https://github.com/jihedbenammar1/COM7203-Football-Scouting/commit/dbb37a25ce9ae34fc25b11391c311ca39fccd0e2)

Conversation exports, dated screenshots, or other evidence files should be stored in `evidence/` if required by the module. This log does not claim that an export or screenshot exists unless it has actually been saved there.

## Declaration of responsibility

Generative AI supported parts of the coding, testing, plotting, documentation, manuscript drafting, editing, referencing, and formatting process. It did not remove my responsibility for the work. I remain responsible for understanding the methods and code, checking the data and outputs, making the analytical decisions, verifying the sources, and ensuring that the submitted assessment follows the module's current AI-use instructions.
