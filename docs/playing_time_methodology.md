# Playing-time methodology

**Date:** 10 November 2026
**Status:** Phase 2B. Exact minutes are not available. Per-90 rates are not calculated.

## What the participation evidence proves

A row with status `started` or `substitute_on` is a confirmed on-pitch appearance. The evidence is the starting lineup, or a substitution row with `playerIn` and an integer minute. That is independent of whether the player has an event in that match. Thirty-two substitute appearances have an entry minute and zero events. They remain on-pitch appearances.

A row with status `unused_substitute` is a confirmed non-appearance. The player is on the bench, not in the lineup, not `playerIn`, and that team-match has a real substitution list. There are 3,191 such rows.

## What stays uncertain

| Situation | Rows | Why it is not a minute |
|---|---:|---|
| Bench player on a substitution list stored as `"null"` | 34 | The list may hide a coming-on. Status is `unknown_bench`. |
| Starter on one of those five team-matches | 55 | The player started. Whether they stayed on is not recorded. |
| Substitution minute | 2,083 entries | An integer on the substitution row, including 56 minutes above 90. It is not seconds played and it is not the whistle. |
| Chained substitution | 3 players | Entry and exit integers are both stored for the middle player. The gap between them is not claimed as minutes played. |
| Non-zero `redCards` | 37 lineup rows not substituted off, plus 2 bench rows | Phase 1B showed that this field matches a card-tag time. It is not an exit time and it is not minutes played. |
| `minutes_played` column | 0 populated | Left empty on purpose. |

Two cohort players each have one `unknown_bench` row and also a confirmed on-pitch appearance elsewhere. Their seasonal membership is on-pitch. That one match is still uncertain and must not be counted as either a confirmed appearance or a confirmed non-appearance.

## Exposure measures that are valid

These are counts of rows, not time.

- Confirmed on-pitch player-match appearances.
- Confirmed unused-substitute player-match rows, reported separately.
- Matches in which a player has at least one confirmed on-pitch row.
- The seasonal split of the provisional cohort: 30 players with a confirmed on-pitch row, 9 unused-only players.

Unknown rows are a third category. They are not added to either denominator.

## Exposure measures that are not valid

- Exact minutes played.
- Per-90 rates, or any rate that divides by 90 or by an assumed match length.
- The last `eventSec` in a half. That is a lower bound on the half, not the whistle.
- A red-card field used as the end of a player's match.
- Treating zero events as evidence that a player did not play.

## Comparisons that would mislead

A higher event count can mean more confirmed appearances, a role that touches the ball more often, or a team that has more of the ball. It is not a measure of ability. The Forward label still mixes roles. The nine unused players have no on-pitch denominator. Comparing them with the 30 on a rate would invent exposure. Players with an unknown bench row need that match left out of both the numerator and the confirmed-appearance denominator, or the comparison has to show the uncertain match separately.

Opponent and team context are not in this table. A 2017/18 appearance does not say anything about a later season.

## How uncertainty should enter later metrics

Phase 2C is not started here. When it is, each player-match feature should keep the participation status and the quality flags beside the event counts.

- Confirmed on-pitch and zero events: numerator stays zero and the appearance stays in the appearance count.
- Unknown bench: exclude that match from an on-pitch rate. Do not impute a substitution.
- Do not fill `minutes_played`.
- Do not calculate per-90 unless a later decision accepts a minutes method that this file does not contain.

## What is still required before a performance comparison

1. Student review of this participation table before it is treated as the authoritative appearance source.
2. A player-match event table that uses these statuses as the denominator rules.
3. A written minimum for how many confirmed appearances a ratio needs before it is shown.
4. No ranking while the Forward role is unresolved and minutes are missing.
