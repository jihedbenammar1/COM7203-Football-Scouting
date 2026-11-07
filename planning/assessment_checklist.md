# Assessment checklist

**Module:** COM7203, Leeds Trinity University  
**Updated:** 7 November 2026  
**Status:** Phase 0. No assessed artefact has been started.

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

## Dataset gate (before slides are final)

Copied here so the proposal cannot be finished on an unseen schema. Operational detail lives in [../data/data_sources.md](../data/data_sources.md).

- [ ] Download original files from the provider or research archive.
- [ ] Record provider, download date, version, licence, and citations.
- [ ] Verify player metadata (birth date, role), match links, event schema, and competition labels.
- [ ] Verify a method for minutes played, including substitutions.
- [ ] Count eligible forwards aged 18–23 on a stated reference date.
- [ ] Check missing values, duplicate IDs, impossible events, and event-code consistency.
- [ ] Confirm each proposed indicator is observable in the files.
- [ ] If a multi-league comparison is not defensible, restrict the study to one league and say why.

## Phase 0 (this scaffold)

- [x] Folder structure created.
- [x] README, charter, decisions log, this checklist, AI log, and data-source register drafted.
- [x] `.gitignore` covers environments, caches, generated artefacts, and large raw/processed data.
- [ ] Student has reviewed every draft and corrected anything that is not their decision.
- [ ] Official brief checked (see the list at the top).
- [ ] Git commit created only after that review, if you want version control.

## Explicitly not started

- Player data and any download or scrape.
- Data dictionary and feature definitions (they need a real schema).
- Literature matrix (sources not yet read).
- Notebooks, source code, tests, and figures.
- Power BI report.
- Assessment 1 slides and Assessment 2 paper.
