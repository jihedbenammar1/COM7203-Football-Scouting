# Project charter

**Status:** Working charter. Phase 1A and Phase 1B are recorded in `docs/data_audit.md`. Not a completed proposal.  
**Date opened:** 7 November 2026  
**Phase 1A note added:** 7 November 2026  
**Student:** Jihed  
**Module:** COM7203, MSc Data Science and Visualisation, Leeds Trinity University  
**Baseline:** [COM7203_Football_Project_Blueprint.md](COM7203_Football_Project_Blueprint.md)

Decisions that are not yet checked against the data or the official brief are marked **TO VERIFY**. Record any change in [decisions_log.md](decisions_log.md).

## Working title

Data-Driven Football Scouting: Identifying and Comparing Young Attacking Players Through Performance Analytics and Visualisation.

## Research question

How can event-level football data and appropriate visualisations support the identification and comparison of young attacking players for recruitment decision support?

This question is still the approved question. Phase 2A proposes a narrower wording in [research_design_v1.md](research_design_v1.md) (decision D024). That proposal is not adopted. The England count uses the source role `Forward`. Central strikers cannot be separated in these files (decision D015).

## Context

Recruitment analysts and football scouts need a transparent way to compare young attacking players from match events, rather than a single opaque rating. Coaching and performance-analysis staff are secondary readers of the same comparison.

This project is a historical retrospective case study. The practical output, if the data allow it, is a documented analytical pipeline and visual comparison that could later inform a wider scouting-tool idea (ScoutMind). The assessed work stops at the case study. It does not deliver a live data feed, price estimates, or a production platform.

## Scope

**In scope (provisional)**

- One historical season window: 2017/18, men's European league football, starting from a source-level event dataset.
- A defined cohort of young attacking players. The working definition is players aged 18–23 on an explicit reference date and labelled as forwards in the source. The source label may be broader than "central striker". That distinction is **TO VERIFY**.
- A written audit of coverage, completeness, and bias.
- Player-level features with stated units and denominators (for example, counts per 90 minutes), using only events the dataset actually contains.
- Descriptive comparison, at least three justified visualisations, and a sensitivity check on the main analytical choices.
- A second analytical view only where it can be explained and supported. A weighted profile is optional. Clustering is optional.
- Clear limits for a scout: what the comparison can and cannot support.

**Out of scope**

- Current-season recruitment advice, future-potential claims, causal claims, and economic valuation.
- Live scraping, unofficial repackaged copies, or any dataset whose licence is unread.
- A full recommendation model or deployed product.
- Assessment slides and the journal paper (later phases, using the university templates).

**Scope fallback (agreed in principle, detail TO VERIFY)**

If minutes played or forward roles cannot be recovered reliably, narrow the question to descriptive attacking-event profiles for one clearly documented cohort. Do not publish an across-league ranking that the data cannot support. If several leagues cannot be compared fairly, restrict the study to one league and explain why.

## Objectives

1. Judge whether a source-level soccer event dataset is fit for this comparison, including its gaps and biases.
2. Build reproducible player-level features with explicit denominators and a careful position rule.
3. Compare young attackers with descriptive statistics, justified charts, and a composite profile only if that profile is transparent and warranted.
4. Test how sensitive the shortlist is to playing time, metric choice, and any weights, and compare at least one alternative approach.
5. State the limits and the practical use for scouts without claiming causes, future ability, or market value.

## Dataset candidates

C1 is the pilot source after the England event audit. C2 has not been opened. Details and checksums are in [../data/data_sources.md](../data/data_sources.md).

| ID | Candidate | Role | Status |
|---|---|---|---|
| C1 | Figshare collection *Soccer match event dataset*, version 5 (Pappalardo and Massucco, 2019). Paper: Pappalardo et al. (2019), *Scientific Data*. | Pilot source. Metadata, matches, and England events audited. Other event leagues not parsed. | Provisional, pending your acceptance of the metric rules |
| C2 | StatsBomb Open Data (Hudl open-data repository) | Fallback if C1 events cannot support the study | TO VERIFY |

Phase 1A downloaded C1 metadata from the Figshare article URLs. The student later placed the original `events.zip`. Phase 1B verified it and extracted only England. Do not replace those files with a Kaggle or GitHub copy. The blueprint records that Week 4 guidance prefers original sources.

## Stakeholders and use

| Reader | Use of the work |
|---|---|
| Recruitment analyst / scout | Compare a short, documented cohort on observable match events |
| Coach / performance analyst | See the same profiles with the measurement limits attached |
| Module assessor | Judge the proposal (Assessment 1) and the completed investigation (Assessment 2) |
| Student | Own the question, the method, the checks, and the written interpretation |

## Deadlines

| Item | Date | Notes |
|---|---|---|
| Assessment 1 submission | 20 November 2026 | Proposal presentation. In-class timing in the week beginning 23 November is recorded in the blueprint — TO VERIFY |
| Assessment 2 submission | 11 December 2026 | Academic journal paper |

Internal targets from the blueprint:

| Dates | Phase | Exit |
|---|---|---|
| 7–8 Nov | 0. Scope and setup | Charter and folders in place; dataset still not downloaded |
| 9–11 Nov | 1. Data feasibility and literature | Audit, data dictionary, literature matrix from sources you have read |
| 12–14 Nov | 2. Method design | Comparison plan, CRISP-DM write-up, ethics and licensing, visualisation sketches |
| 15–19 Nov | 3. Presentation | Slides in the lecturer template, notes, timing, AI disclosure |
| 20 Nov | Assessment 1 | Upload before the Moodle deadline |
| 21 Nov–2 Dec | 4. Implementation | Reproducible analysis, figures, tests, evaluation |
| 3–7 Dec | 5. Journal paper | Paper in the lecturer template |
| 8–10 Dec | 6. Final checks | Citations, figures, AI log, formatting |
| 11 Dec | Assessment 2 | University deadline |

## Proposed workflow (CRISP-DM)

Use the six CRISP-DM phases as the project spine. Official phase names are kept as published in the CRISP-DM process. Fit with COM7203 marking guidance is **TO VERIFY**.

1. **Business understanding.** Fix the question, the scout as stakeholder, and the claim the project will not make (no causation, no valuation, no "future star" label). This charter is that phase in draft.
2. **Data understanding.** Download from the provider, record provenance, and check birth date, role, match links, event codes, competition labels, and a method for minutes that includes substitutions. Count the eligible cohort only after the reference date and position rule are written down.
3. **Data preparation.** Clean only through code. Keep `data/raw/` unchanged. Write each feature's source fields, unit, and formula next to the code. Add no indicator the files do not contain.
4. **Modeling.** Start with description. Add a weighted profile only with published weights and a reason for each weight. A second method (for example clustering) is a comparison, not a requirement.
5. **Evaluation.** Repeat the comparison under another minutes threshold and another metric or weight set. Report where the shortlist changes. Describe missingness and outliers. Do not treat a score as a prediction of ability.
6. **Deployment.** Export figures that each answer one scouting question. Add a Power BI profile only if the player summary is stable. Document how to rerun the steps. Stop at a coursework prototype.

## Quality gates

- Follow the Leeds Trinity presentation and journal templates.
- Log generative AI use in [ai_usage_log.md](ai_usage_log.md) and keep dated exports in `evidence/`.
- Verify every citation and every number before it appears in a slide or the paper.
- Explain each indicator's source, unit, calculation, and limit.
- Separate association from causation, potential, and price.
- Meet the descriptive case study before any optional machine-learning extension.

## Open questions

All of these block Phase 1 analysis. They do not block this scaffold.

| # | Question | Status |
|---|---|---|
| 1 | Is the cohort all source-labelled forwards, or central strikers only? | Forwards can be counted. Central strikers have no field. See D015. |
| 2 | Is C1 acceptable, or is C2 required? | England events were audited. C2 was not audited and is not the next step. |
| 3 | Can minutes played be rebuilt, including substitutions? | Card times match event tags. Exact minutes and per-90 rates do not. See D021. |
| 4 | Which calendar date defines age 18–23, and what minimum minutes is defensible? | 1 August 2017 is proposed only. It yields 39 England squad forwards. Not final. Minutes threshold still open. |
| 5 | Is a five-league comparison fair, or should the pilot be one league? | Pilot is English first division, `wyId` 364. Expansion is not the next step. |
| 6 | Which charts are justified, and is a composite score warranted? | TO VERIFY after descriptive results |
| 7 | Does the module accept CRISP-DM as the named methodology? | TO VERIFY with the brief and lecturer |
| 8 | What are the official weight, length, slide count, referencing, and AI-disclosure rules? | TO VERIFY. `docs/assessment_briefs/` was still empty on 10 November 2026. The storyboard follows the blueprint's seven headings only. |
| 9 | Which Python version and libraries, and is Power BI expected or optional? | Audit script uses the standard library. Analysis libraries still TO VERIFY. |
| 10 | What attribution does the chosen licence require on figures? | Files are CC BY 4.0. The caption wording is still to be taken from the licence. |

## Before Phase 1

1. Review this charter and accept or edit the working title, question, and scope.
2. Open the official COM7203 briefs and templates and correct the checklist where the blueprint and the brief differ.
3. Decide the first download (metadata plus one league, as in blueprint step 3) and log it in `data/data_sources.md` on the day you download it.
4. Read the data-descriptor paper before citing it.
