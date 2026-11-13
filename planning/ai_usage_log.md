# Generative AI usage log

**Module:** COM7203, Leeds Trinity University  
**Student:** Jihed  
**Purpose:** Dated record of generative-AI assistance for the required disclosure. This file is evidence of process. It is not a substitute for your own analysis or writing.

## Rules of use

- You remain responsible for the research question, method, interpretation, and submitted words.
- Add a row on the day a tool is used. Keep the prompt export or chat reference in `evidence/` when the brief requires it.
- Verify sources, numbers, schemas, and licences yourself. If a tool suggests a citation or a statistic, treat it as unverified until you have opened the original.
- Do not paste tool output into the slides or the paper until you have rewritten it in your own argument and checked it.
- The disclosure format required by the module is **TO VERIFY** against the assessment brief.

## Log

| ID | Date | Tool | Task | What the tool produced | What I still have to do | Evidence |
|---|---|---|---|---|---|---|
| AI001 | 2026-11-07 | Cursor Agent (Grok 4.7), Agent mode | Phase 0 scaffolding from the planning blueprint and the student brief | Folder layout; `.gitignore`; drafts of `README.md`, `planning/project_charter.md`, `planning/decisions_log.md`, `planning/assessment_checklist.md`, this log, and `data/data_sources.md`. Moved the existing blueprint from `planing/` to `planning/` without copying it. | Read and edit every draft. Confirm official deadlines and templates. Do not treat these files as assessed writing. No data were downloaded and no results were produced. | This chat session, 7 November 2026. Export a copy into `evidence/` if the brief asks for a transcript. PENDING STUDENT REVIEW. |
| AI002 | 2026-11-07 | Cursor Agent (Grok 4.7), Agent mode | Phase 1A source check, download, and metadata audit | Retrieved the Figshare API records and the Scientific Data HTML page. Downloaded six original files into `data/raw/wyscout/`. Did not download `events.zip`. Wrote and ran `src/audit_wyscout.py` and `tests/test_data_audit.py`. Drafted the manifest, `docs/data_audit.md`, `docs/data_dictionary.md`, `data/README.md`, and updates to the source register, charter, checklist, and this log. Counts in the audit note come from that script on those files. | Re-run the script and the tests. Correct any sentence that overstates a result. Do not paste this note into the slides. The age rule and the card-minute reading still need your decision. Official briefs were not in `docs/assessment_briefs/`. | This chat session, 7 November 2026. PENDING STUDENT REVIEW. |
| AI003 | 2026-11-07 | Cursor Agent (Grok 4.7), Agent mode | Phase 1B England event audit | The student had already placed `events.zip`. The agent did not download it. It verified size, MD5, and SHA-256, extracted only `events_England.json`, wrote and ran `src/audit_england_events.py` and `tests/test_england_events.py`, and drafted the Phase 1B updates to the audit, dictionary, manifest, source register, decisions log, and this log. Counts come from that script. | Re-run the tests. Do not paste this note into slides or the paper. The age rule is still your decision. No rankings or per-90 rates were calculated. | This chat session, 7 November 2026. PENDING STUDENT REVIEW. |
| AI004 | 2026-11-10 | Cursor Agent (Grok 4.7), Agent mode | Phase 2A literature and methodology | Searched publisher and DOI pages. Drafted `literature/search_strategy.md`, `literature/literature_matrix.csv`, `literature/reading_notes.md`, `planning/research_design_v1.md`, `docs/metrics_decisions.md`, `presentation/slide_storyboard.md`, and the decision and checklist updates. Did not change the approved research question. Did not calculate player statistics or draw figures. | Read every note and accept or reject the proposed question. Read the two papers whose full texts were unavailable before citing them beyond the notes. Rewrite any slide argument in your own words. Official briefs were still absent. | This chat session, 10 November 2026. PENDING STUDENT REVIEW. |
| AI005 | 2026-11-10 | Cursor Agent (Grok 4.7), Agent mode | Phase 2B participation table and quality review | Wrote `src/build_player_participation.py` and `tests/test_player_participation.py`. Ran the full test suite. Drafted the participation validation, playing-time note, quality review, and rubric matrix. Did not calculate minutes, per-90 rates, rankings, or Phase 2C features. Did not change the approved research question. | Re-run the tests. Accept or reject D029 before Phase 2C. Do not paste these notes into the slides or the paper. The official briefs are still not in the repository. | This chat session, 10 November 2026. PENDING STUDENT REVIEW. |
| AI006 | 2026-11-10 | Cursor Agent (Grok 4.7), Agent mode | Phase 2C player-match and player-season features | Wrote `src/build_player_features.py`, `tests/test_player_features.py`, the feature specification, the validation note, and the engineering note. Used the Phase 2B table under the phase instruction and left D029 Provisional. Did not calculate minutes, per-90 rates, rankings, weights, or models. Did not change the approved research question. | Re-run the tests. Read the seven unused rows that still have events before treating any season total as complete. Do not paste these notes into the slides or the paper. Official briefs are still absent. | This chat session, 10 November 2026. PENDING STUDENT REVIEW. |
| AI007 | 2026-11-10 | Cursor Agent (Grok 4.7), Agent mode | Phase 3A exploratory analysis and the 82-event conflict review | Investigated the seven unused rows, left their status unchanged, and wrote the conflict note. Wrote `src/exploratory_analysis.py`, `tests/test_exploratory_analysis.py`, nine figures, and the exploratory and limitations notes. Proposed D032–D036 without accepting D014, D024, D025, or D029. Installed Matplotlib 3.11.2 because it was not already present. Did not rank players or fit a model. | Re-run the tests. Read the conflict note before quoting a league-wide total. Do not paste these notes or figures into the slides until you have checked each number and rewritten the argument. Official briefs are still absent. | This chat session, 10 November 2026. PENDING STUDENT REVIEW. |

## Row template

```text
| AIxxx | YYYY-MM-DD | Tool and mode | Task in one line | Files or text produced | Checks I completed, or "PENDING" | Path in evidence/ or "not exported" |
```

## Not a use of AI in this phase

Phase 0 did not use a generative tool to choose a dataset, invent a schema, calculate player metrics, write slides, or draft the journal paper. Those tasks are future rows if a tool is used, and they still need your sign-off.
