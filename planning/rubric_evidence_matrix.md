# Rubric evidence matrix

**Date:** 10 November 2026, updated after Phase 2C. The feature counts below are verified by `tests/test_player_features.py`. The chart ideas remain proposed.
**Limit:** `docs/assessment_briefs/` contains no official brief or template. This matrix uses the blueprint's record of Assessment 1 and Assessment 2. Every official criterion is **TO VERIFY**. Nothing here is a predicted mark.

The blueprint records Assessment 1 as a critical proposal presentation and Assessment 2 as a completed investigation in the journal template. Distinction-level work, as described in the task brief for this phase, needs original judgement and supported limits. Those phrases are not quoted from a Moodle file.

## Assessment 1 — proposal presentation

| Criterion (blueprint, unverified) | Evidence already available | Remaining work | Quality concern | Action |
|---|---|---|---|---|
| Problem and one research question | Charter question. D024 proposes a narrower question and is not adopted. | Accept or reject D024. | The approved wording still says "identification". | Decide before slides are written. |
| Literature and critical evaluation | Seven DOI-checked sources in `literature/literature_matrix.csv`. Five full texts read. | Full texts of O'Donoghue et al. (2012) and Perin et al. (2018). | Citing the unread pages beyond their abstracts would be an integrity failure. | Read or narrow the claims. |
| Dataset evaluation | Phase 1A and 1B audits, manifest, checksums. England only. | None for the audit itself. | Collection v5 is not the paper's v2. Player-file count differs from the paper. | Keep both facts on the data slide. |
| Method, alternatives, justification | `planning/research_design_v1.md`. Phase 2B participation rules. Phase 2C ratios in `docs/metrics_specification.md`. | CRISP-DM's fit with the module is unverified. | A per-90 method is still not justified. | Present counts of appearances, not minutes. |
| Planned visualisations | Storyboard only. No figures drawn. The feature table now has shot origins and pass coordinates. | Draw figures only after this phase is reviewed. Phase 2C does not draw them. | A chart of raw counts can be read as a ranking. | Captions must say counts are not ability. |
| Ethics, licence, limits | CC BY 4.0 recorded. Names and birth dates are personal data. Participation limits are now explicit. | Caption wording taken from the licence. No ethics paper was read. | Publishing a named ranking of the 39 would overclaim. | Keep named rankings out. |
| Expected outcomes | Audits and the participation table are real. The comparison is still proposed. | Do not present Phase 2B counts as a scouting conclusion. | Mixing verified counts with proposed charts. | Label each number as verified or proposed. |
| References and AI disclosure | Literature matrix. AI log through AI006. | Disclosure format is unverified. | AI drafts are not submission text. | Rewrite in your own argument. |

## Assessment 2 — journal investigation

| Criterion (blueprint, unverified) | Evidence already available | Remaining work | Quality concern | Action |
|---|---|---|---|---|
| Complete investigation in the template | No paper file. Template not in the repository. | Obtain the template. Write the paper later. | Starting the paper before the question is accepted. | Do not draft the paper in this phase. |
| Literature support | Same seven sources, with two access limits. | Full reading of the two closed papers. | Weak citation of visualisation and inference. | Same action as Assessment 1. |
| Data preparation | Phase 2B table. Phase 2C feature tables and tests. Raw files unchanged. D029 is not accepted. | Student review of D029 and of the seven unused rows that still have events. | Using unknown bench rows, or those seven unused rows, as on-pitch performance. | Both are excluded from season on-pitch sums. |
| Analysis and findings | Verified counts: 380 matches, 643,150 events, 13,668 feature rows, cohort 39 / 30 / 9, and the on-pitch cohort sums in `docs/feature_validation.md`. | No comparison, chart, or model in this phase. | The 30/9 split is seasonal. Match-level zeros and the 82 events on unused rows are different results. | Report each separately. A count is not a ranking. |
| Critical evaluation and limitations | Audits, metric rules, playing-time note, this matrix. | Sensitivity to the age date is counted in Phase 1A and not rerun as a second participation table. | One age date is still a proposal. | Keep D014 provisional. |
| Recommendations | Not written as advice to a club. | Only after the comparison exists. | A recommendation that names a signing would be unsupported. | Stay inside one historical season. |
| Evidence matches code | Tests cover the audits, the participation table, and the feature table. Processed CSV is rebuilt by the script. | Re-run before any number is copied into the paper. | Hand-typed totals. | Copy from the script output. |

## Separate labels

| Label | Items |
|---|---|
| Completed and verified | Metadata audit, England event audit, literature matrix with access flags, participation table, and the Phase 2C feature counts named in `docs/feature_validation.md`. |
| Proposed, not adopted | D024 research question. D014 age date. Visualisation storyboard. CRISP-DM as the module's required method. |
| Unsupported if stated as a result | Exact minutes, per-90 rates, expected goals, market value, a single goals or assists total, a player ranking, central-striker identity. |
| Optional and not started | PlayeRank, VAEP, clustering, a weighted score, other leagues, a dashboard. |
