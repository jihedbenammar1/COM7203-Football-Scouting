# Assessment checklist

**Module:** COM7203, Leeds Trinity University  
**Updated:** 10 November 2026  
**Status:** Phase 3A exploratory figures built and tested. Official briefs still missing. No assessed slides or paper. D014, D024, D025, and D029 are still not accepted.

Items taken from the planning blueprint are marked **TO VERIFY** until they are checked against the official brief and the lecturer templates on Moodle. Tick a box only when you have done the check yourself.

## Official requirements to confirm

- [ ] **TO VERIFY** — Assessment 1 weight (blueprint records 30%).
- [ ] **TO VERIFY** — Assessment 1 format (blueprint records a 15-minute presentation plus 5-minute Q&A, or a recording of about 20 minutes).
- [ ] **TO VERIFY** — Assessment 1 in-class week (blueprint records the week beginning 23 November 2026) and the Moodle upload time on 20 November 2026.
- [ ] **TO VERIFY** — Assessment 2 weight (blueprint records 70%).
- [ ] **TO VERIFY** — Assessment 2 length and exclusions (blueprint records about 4,000 words excluding abstract, references, and appendices).
- [ ] **TO VERIFY** — APA 7 is the required reference style.
- [ ] **TO VERIFY** — Generative-AI disclosure format, and what must be attached as evidence.
- [ ] **TO VERIFY** — Download the university presentation template and the journal-paper template. Do not design a substitute layout.
- [ ] **TO VERIFY** — Week 4 guidance on original data sources rather than Kaggle repackages.

## Assessment 1 — proposal presentation (deadline 20 November 2026)

Content headings below follow the blueprint's reading of the lecturer template. Confirm the headings before writing slides.

- [ ] Problem context, one research question, stakeholders.
- [ ] Literature review and critical evaluation (core sources you have read, with strengths and weaknesses).
- [ ] Data source and dataset evaluation (coverage, variables, quality, risks).
- [ ] Proposed methodology, analytical alternatives, and justifications (CRISP-DM if confirmed).
- [ ] Proposed visualisations and any dashboard: the question each chart answers.
- [ ] Ethics, law (licence and privacy), and practical limitations.
- [ ] Expected outcomes, usefulness to stakeholders, conclusion.
- [ ] References in the required style.
- [ ] AI-use disclosure and evidence, as instructed.
- [ ] Speaker notes, timed practice, and likely Q&A.
- [ ] Slides are your own argument. Planning notes in this repo are not the submission.

## Assessment 2 — journal paper (deadline 11 December 2026)

- [ ] Full investigation written in the lecturer's journal template.
- [ ] Results match code outputs. No figure or table is typed in by hand from memory.
- [ ] Indicators have source, unit, formula, and limit.
- [ ] Sensitivity or an alternative approach is reported.
- [ ] Claims stay inside what a historical event dataset can support.
- [ ] Citations and AI disclosure match the final text.
- [ ] Proofread, formatting, and Moodle upload (internal target 8–10 December).

## Phase 1A data audit

- [x] Figshare collection version, licence, citation, and file URLs checked against the API.
- [x] Scientific Data paper read from the Nature page and Crossref. Collection v2 in the paper versus v5 downloaded is recorded.
- [x] Original metadata and `matches.zip` downloaded. Checksums recorded.
- [x] `events.zip` left undownloaded in Phase 1A. The student placed it before Phase 1B.
- [x] England competition, roles, birth dates, lineups, and substitutions audited from the files.
- [ ] Official briefs were not in `docs/assessment_briefs/` on 7 November 2026 or on 10 November 2026. The folder was empty.
- [x] England event schema and event-code checks. See Phase 1B below.
- [ ] Per-90 features. Not justified. Do not calculate them yet.

## Dataset gate (before slides are final)

Copied here so the proposal cannot be finished on an unseen schema. Operational detail lives in [../data/data_sources.md](../data/data_sources.md).

- [x] Download original metadata and match files from the Figshare article URLs. The student placed `events.zip`; Phase 1B verified it.
- [x] Record provider, version, licence, citations, and checksums in the provenance manifest.
- [x] Verify player birth date and role, match links, competition labels, and the England event schema.
- [ ] Verify a method for minutes played. Card minutes match event tags. Exact minutes are still not available.
- [x] Count eligible forwards aged 18–23 on the proposed date 1 August 2017. The date is not final. Thirty of 39 have events. Central strikers cannot be counted from these files.
- [x] Check England event identity, coordinates, and event-code agreement. Offside subtype fields are empty on 1,558 rows.
- [x] Confirm which indicators the England events support. Expected goals and market value are absent. Per-90 rates are not calculated.
- [x] Restrict the current pilot to English first division (`wyId` 364), with the reason in `docs/data_audit.md`.

## Phase 0 (this scaffold)

- [x] Folder structure created.
- [x] README, charter, decisions log, this checklist, AI log, and data-source register drafted.
- [x] `.gitignore` covers environments, caches, generated artefacts, and large raw/processed data.
- [ ] Student has reviewed every draft and corrected anything that is not their decision.
- [ ] Official brief checked (see the list at the top).
- [ ] Git commit created only after that review, if you want version control.

## Phase 1B England events

- [x] Archive size and MD5 checked against Figshare. SHA-256 recorded.
- [x] Only `events_England.json` extracted. Other members listed and left inside the zip.
- [x] Record count, links, cohort appearances, and published-label metrics written in `docs/data_audit.md`.
- [x] Tests added in `tests/test_england_events.py`.
- [ ] Student review of the metric rules before any player comparison.

## Phase 2A research design

- [x] Approved research question reviewed. A narrower question is proposed and not adopted.
- [x] Seven sources recorded with DOIs. Two full texts were not accessible and are marked as such.
- [x] Descriptive method and rejected alternatives written in `planning/research_design_v1.md`.
- [x] Metric rules written in `docs/metrics_decisions.md`. No player values calculated.
- [x] Seven-slide storyboard drafted from the blueprint, not from a lecturer file in this repository.
- [ ] Student accepts or rejects the proposed question.
- [ ] Full texts of O'Donoghue et al. (2012) and Perin et al. (2018) read, or those claims removed.

## Phase 2B participation

- [x] Player-match table built from England lineups, benches, and substitutions.
- [x] `null` substitution lists kept as unknown bench rows, not unused substitutes.
- [x] Zero-event substitute appearances kept as on-pitch.
- [x] Minutes played left empty. No per-90 values.
- [x] Tests in `tests/test_player_participation.py`. The 10 November 2026 suite before Phase 2C passed 29 tests.
- [ ] Student review of D029. Phase 2C used the table under instruction and did not mark this accepted.

## Phase 2C features

- [x] Player-match counts, tag splits, and coordinates built from England events and the Phase 2B rows.
- [x] Confirmed zero-event appearances retained. Unknown bench rows left uncertain. Unused rows with events flagged and excluded from on-pitch season sums.
- [x] All 39 cohort players retained. Ratios with a zero denominator left blank. No minutes and no per-90 rates.
- [x] Tests in `tests/test_player_features.py`.
- [x] Student instruction for Phase 3A produced exploratory figures. This is not an acceptance of the feature rules.
- [ ] Student review of the feature tables and of D029.

## Phase 3A exploration

- [x] Seven unused rows with events investigated and left unchanged.
- [x] Cohort description, exposure screens, and nine figures.
- [x] No ranking, per-90 rate, or model.
- [x] Tests in `tests/test_exploratory_analysis.py`.
- [ ] Student review before the figures are copied into slides.

## Explicitly not started

- Player rankings, composite scores, and drawn charts.
- Power BI report.
- Assessment 1 slides and Assessment 2 paper.
