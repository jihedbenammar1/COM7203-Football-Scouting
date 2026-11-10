# Assessment 1 storyboard

**Date:** 10 November 2026  
**Status:** Planning notes. These are not slides.  
**Structure:** Seven content slides from section 7 of `planning/COM7203_Football_Project_Blueprint.md`, which records the lecturer template. `docs/assessment_briefs/` had no brief and no template on 10 November 2026. Confirm the headings against Moodle before building slides.

The blueprint also lists an eighth item: APA 7 references and the AI disclosure. That is not one of the seven content slides. It still has to be in the submission once the brief confirms the format.

Timing in the blueprint is 15 minutes plus 5 minutes of questions, or a recording of about 20 minutes. That timing is **TO VERIFY**.

Do not put a player ranking, a per-90 number, or a chart of invented values on any slide.

## Slide 1 — Problem and research question

**Argument to develop.** Recruitment comparison is not the same task as naming a future signing. The approved question asks how event data and visualisations can support identification and comparison. After the audit, identification cannot mean prediction. Comparison is possible only inside one season, one role label, and one set of published event rules.

**Evidence.** Charter question. Cohort: 39 provisional young forwards, 30 with events, 9 bench-only. Minutes not established.

**Citations.** Decroos et al. (2019) for the recruitment use of actions rather than goals. Pappalardo et al. (2019, PlayeRank) for the claim that one-dimensional metrics are a weak comparison. Do not cite their rankings as your result.

**Visual idea.** One sentence for the approved question, and a second sentence for the proposed narrower question, labelled as a proposal. No chart.

**Likely questions.** Why change the question? Is "identification" still in the project? Who is the stakeholder if the output is not a shortlist?

## Slide 2 — Literature review

**Argument to develop.** The papers justify a transparent comparison and also explain why their own ratings are not copied. Dataset paper: what the logs are. PlayeRank: role and multidimensional rating, not reproduced. VAEP: context and vendor limits, not trained. Mackenzie and Cushion: small samples and definitions. O'Donoghue et al.: do not treat events as independent cases, from the abstract only. Altmann et al.: time on the clock is not a stable exposure, in a different data type. Perin et al.: design a chart for a task, from the abstract only.

**Evidence.** `literature/literature_matrix.csv` and the access column. Say which two papers were not read in full.

**Citations.** L01–L07. Liu et al. (2013) stays out. It is OPTA, and the full text was not read.

**Visual idea.** A small table of seven sources with one use and one limit each. Not a theory diagram that implies a causal model.

**Likely questions.** Why these seven? Why not a systematic review? How can you cite O'Donoghue or Perin if you have not read the article? What is the difference between PlayeRank and your method?

## Slide 3 — Dataset and evaluation

**Argument to develop.** The pilot is fit for event counts and unfit for rates, expected goals, and striker identity. The competition name in the file is English first division, not a string "Premier League".

**Evidence.** 380 matches, 643,150 events, unique ids, 10 event names, pass accuracy partition 271,280 and 57,377, Goal tag split 914 / 1,019 / 74, `playerId` 0 on 48,031 events, Offside subtypes empty on 1,558 rows. Checksums in the manifest. Collection v5 versus the paper's v2.

**Citations.** Pappalardo et al. (2019, *Scientific Data*). Decroos et al. (2019) on duels stored twice and inexact shot end locations.

**Visual idea.** A coverage diagram: files used, England extract, six leagues left inside the zip. A short quality list, not a player chart.

**Likely questions.** Why trust human-tagged events? Why not StatsBomb? Why is the player count different from the paper? What does `playerId` 0 mean?

## Slide 4 — Methodology

**Argument to develop.** CRISP-DM organises the work. The analytical choice is description: frequencies, within-event ratios with denominators, and exposure counted as matches with an event. Alternatives are shown and rejected for a stated reason.

**Evidence.** `planning/research_design_v1.md` and `docs/metrics_decisions.md`. Age rule still provisional: 39 on 1 August 2017, 38 on the first match date, 37 on the last.

**Citations.** Mackenzie and Cushion (2013) on definitions and sample size. O'Donoghue et al. (2012), abstract only, on the unit of analysis. Altmann et al. (2023) only as a warning about time, not as a source of minutes.

**Visual idea.** One table: selected method, alternative, reason for not using the alternative. CRISP-DM as six labels with "done" or "not started". No formula that divides by 90.

**Likely questions.** Why not machine learning if the module is data science? Why are ratios acceptable when per-90 rates are not? What is the minimum event count? Is CRISP-DM required?

## Slide 5 — Proposed visualisations

**Argument to develop.** Each figure answers one comparison question and shows its limit on the figure. None of them ranks ability.

**Evidence.** The chart table in this file, section "Figures". Coordinates exist and are inside 0–100. No figure has been drawn, so the slide shows a wireframe and empty axes, not example players.

**Citations.** Perin et al. (2018), abstract only, for designing around a task and a reader. Decroos et al. (2019) for not treating a shot coordinate as the place the shot ended.

**Visual idea.** Grey wireframes. A banner on each: "counts, not per 90".

**Likely questions.** Why will a scatter not become a ranking? How will overplotting be handled? Why is Power BI not built yet? What decision can a scout make from a shot map?

## Slide 6 — Ethical and practical challenges

**Argument to develop.** The licence allows reuse with attribution. The analysis can still harm if it publishes a named ranking of young players from incomplete data. Historical data cannot guide a current transfer.

**Evidence.** CC BY 4.0 on the Figshare articles. Birth dates and names are in `players.json`. Nine players would be invisible in an event chart. Position is incomplete. One men's league, one season.

**Citations.** Mackenzie and Cushion (2013) on generalising from a narrow sample. Decroos et al. (2019) on the difficulty of comparing across teams and leagues. No ethics paper was included. Do not invent one.

**Visual idea.** Two columns: what the scout can use, what the scout must not conclude. No player names.

**Likely questions.** Is public professional data still personal data? What attribution goes on a figure? Could the cohort be identified even without names? Where is the ethics approval?

## Slide 7 — Expected outcomes and conclusions

**Argument to develop.** The expected output of Assessment 2 is a reproducible player-event table, a small set of charts, and a written limit. The expected finding is not a list of the best forwards. A useful result is to show which comparisons survive the missing minutes and which collapse into tag artefacts.

**Evidence.** Phase 1B recommendation: keep one league; count shots, passes, accuracy, and duels; keep Goal, assist, and keyPass tags tied to event type.

**Citations.** Only sources already on slides 2–6. No new paper.

**Visual idea.** A three-line expected outcome: data product, decision the product can support, decision it cannot support.

**Likely questions.** What will you do if the ratios are dominated by playing time? What feedback do you need before Assessment 2? When will you freeze the question?

## Figures named on slide 5

No numbers in these figures have been calculated at player level.

| Figure | Question it answers | Data it needs | Limit | Reader |
|---|---|---|---|---|
| Bar chart of shot counts and pass counts | Who among the 30 appears more often in those event types? | Player id, `eventName`, cohort list | A higher bar can mean more matches, not a better player | Scout, with the assessor checking the caption |
| Scatter of pass count against accurate-pass ratio | Is a high ratio based on many passes or a handful? | Passes, tag 1801, tag 1802 | Unstable at small pass counts. Not a creative-passing score | Scout |
| Paired comparison of two or three players | How do selected profiles differ on the same scales? | The same counts, plus duel subtypes | The pair is an illustration. It is not the top of a ranking | Scout and coach |
| Shot-origin map | Where are recorded shot events on the 0–100 scale? | Shot events and `positions` | Origin, not the end location. Not expected goals. One league-wide shot has `playerId` 0 | Scout |
| Pass map | Where do recorded passes start and end? | Pass events and two positions | Overplotting. Attacking-team orientation. Volume is not value | Scout |
| Dashboard wireframe | Can the same limits stay visible when the view is filtered? | The player table, once it exists | Not built. Filters cannot create minutes that are absent | Assessor now, scout only if a later prototype is justified |

## Before any slide is built

1. Accept or reject the proposed question.
2. Obtain the lecturer template from Moodle. `docs/assessment_briefs/` is empty.
3. Read the full texts of O'Donoghue et al. (2012) and Perin et al. (2018), or drop any claim that depends on the unread pages.
4. Rewrite the notes in your own spoken argument. The AI log row AI004 covers this draft.
