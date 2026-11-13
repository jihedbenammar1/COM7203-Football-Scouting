"""Phase 3B comparison of confirmed appearances and starts.

The provisional cohort and the research question are unchanged. A confirmed
appearance is a start or a recorded substitute appearance. It is not a count
of minutes. Pass accuracy is accurate-tag passes divided by pass attempts.
The ratio is None when the player attempted no passes.

A leave-one-out check removes one of that player's matches and recalculates
the pooled ratio. A change of 0.05 is a five-percentage-point reporting
threshold for this note. This comparison does not run a significance test,
and the threshold is not a ranking or a measure of ability.

Run from the repository root:

    py -3 src/compare_appearance_profiles.py
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import audit_england_events as events_audit
import build_player_features as features
import build_player_participation as participation
import exploratory_analysis as explore

REPO_ROOT = Path(__file__).resolve().parents[1]
SUMMARY_PATH = REPO_ROOT / "data" / "processed" / "phase3b_profile_summary.json"

# Five-percentage-point reporting threshold. This is not a significance test.
MATERIAL_ABSOLUTE_CHANGE = 0.05

COUNT_FIELDS = (
    "event_count",
    "shot_count",
    "pass_attempts",
    "accurate_passes",
    "inaccurate_passes",
    "duel_count",
)


def summarise_matches(rows: list[dict]) -> dict:
    """Pool match rows. Pass accuracy is undefined when there are no passes."""
    totals = {field: sum(row[field] for row in rows) for field in COUNT_FIELDS}
    totals["appearances"] = len(rows)
    totals["pass_accuracy"] = features.ratio(totals["accurate_passes"], totals["pass_attempts"])
    return totals


def leave_one_match_out(rows: list[dict]) -> dict:
    """Recalculate pooled pass accuracy after removing each match once."""
    full = summarise_matches(rows)
    checks = []
    for index, row in enumerate(rows):
        reduced = summarise_matches(rows[:index] + rows[index + 1 :])
        change = None
        if full["pass_accuracy"] is not None and reduced["pass_accuracy"] is not None:
            change = abs(full["pass_accuracy"] - reduced["pass_accuracy"])
        checks.append(
            {
                "match_id": row["match_id"],
                "team_id": row["team_id"],
                "participation_status": row["participation_status"],
                "removed_pass_attempts": row["pass_attempts"],
                "removed_accurate_passes": row["accurate_passes"],
                "remaining_appearances": reduced["appearances"],
                "remaining_pass_attempts": reduced["pass_attempts"],
                "remaining_pass_accuracy": reduced["pass_accuracy"],
                "absolute_change": change,
            }
        )
    defined = [item for item in checks if item["absolute_change"] is not None]
    influential = None
    if defined:
        influential = max(defined, key=lambda item: (item["absolute_change"], item["match_id"], item["team_id"]))
    matches_with_a_pass = sum(row["pass_attempts"] > 0 for row in rows)
    max_change = None if influential is None else influential["absolute_change"]
    if full["pass_attempts"] == 0:
        evidence = "undefined"
    elif matches_with_a_pass < 2:
        evidence = "too_little_evidence"
    elif max_change is not None and max_change >= MATERIAL_ABSOLUTE_CHANGE:
        evidence = "single_match_changes_ratio"
    else:
        evidence = "not_moved_by_one_match_under_the_reporting_label"
    return {
        "pass_accuracy": full["pass_accuracy"],
        "pass_attempts": full["pass_attempts"],
        "accurate_passes": full["accurate_passes"],
        "appearances": full["appearances"],
        "matches_with_a_pass": matches_with_a_pass,
        "max_absolute_change": max_change,
        "influential_match": influential,
        "evidence": evidence,
    }


def _cohort_matches(match_rows: list[dict]) -> dict[int, list[dict]]:
    grouped: dict[int, list[dict]] = defaultdict(list)
    for row in match_rows:
        if row["in_provisional_young_forward_cohort"] and row["exposure_class"] == "confirmed_on_pitch":
            grouped[row["player_id"]].append(row)
    return grouped


def compare_profiles(match_rows: list[dict], season_rows: list[dict], players_by_id: dict) -> dict:
    """Compare every provisional cohort player on all appearances and on starts."""
    cohort_ids = sorted(
        row["player_id"] for row in season_rows if row["in_provisional_young_forward_cohort"]
    )
    by_player = _cohort_matches(match_rows)
    players = []
    for player_id in cohort_ids:
        rows = by_player.get(player_id, [])
        starts = [row for row in rows if row["participation_status"] == "started"]
        substitutes = [row for row in rows if row["participation_status"] == "substitute_on"]
        all_profile = summarise_matches(rows)
        start_profile = summarise_matches(starts)
        all_check = leave_one_match_out(rows)
        start_check = leave_one_match_out(starts)
        accuracy_difference = None
        if all_profile["pass_accuracy"] is not None and start_profile["pass_accuracy"] is not None:
            accuracy_difference = abs(all_profile["pass_accuracy"] - start_profile["pass_accuracy"])
        players.append(
            {
                "player_id": player_id,
                "label": explore.player_label(players_by_id.get(player_id), player_id),
                "confirmed_appearances": all_profile["appearances"],
                "starts": start_profile["appearances"],
                "substitute_appearances": len(substitutes),
                "all_confirmed": all_profile,
                "starts_only": start_profile,
                "all_confirmed_leave_one_out": all_check,
                "starts_only_leave_one_out": start_check,
                "absolute_accuracy_difference": accuracy_difference,
                "profiles_differ_by_reporting_label": (
                    accuracy_difference is not None and accuracy_difference >= MATERIAL_ABSOLUTE_CHANGE
                ),
            }
        )
    all_rows = [row for rows in by_player.values() for row in rows]
    start_rows = [row for row in all_rows if row["participation_status"] == "started"]
    return {
        "cohort_players": len(players),
        "material_absolute_change": MATERIAL_ABSOLUTE_CHANGE,
        "reporting_label": (
            "A change of 0.05 in the pass-tag ratio is a five-percentage-point reporting threshold. "
            "This comparison does not run a significance test."
        ),
        "all_confirmed_pool": summarise_matches(all_rows),
        "starts_only_pool": summarise_matches(start_rows),
        "players_with_a_confirmed_appearance": sum(player["confirmed_appearances"] > 0 for player in players),
        "players_with_a_start": sum(player["starts"] > 0 for player in players),
        "players_only_as_substitute": sum(
            player["confirmed_appearances"] > 0 and player["starts"] == 0 for player in players
        ),
        "players": players,
    }


def _round(value):
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, dict):
        return {key: _round(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_round(item) for item in value]
    return value


def main() -> None:
    matches, players, events = participation.load_inputs()
    participation_rows, _summary = participation.build_rows(matches, players, events)
    tag_map = events_audit.load_tag_name_map(participation.RAW_DIR / "tags2name.csv")
    match_rows, season_rows, _feature_summary = features.build_features(participation_rows, events, tag_map)
    comparison = compare_profiles(match_rows, season_rows, players)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(json.dumps(_round(comparison), indent=2), encoding="utf-8")
    evidence = {}
    for player in comparison["players"]:
        label = player["all_confirmed_leave_one_out"]["evidence"]
        evidence[label] = evidence.get(label, 0) + 1
    print(json.dumps(
        {
            "cohort_players": comparison["cohort_players"],
            "all_confirmed": comparison["all_confirmed_pool"],
            "starts_only": comparison["starts_only_pool"],
            "players_with_a_start": comparison["players_with_a_start"],
            "players_only_as_substitute": comparison["players_only_as_substitute"],
            "leave_one_out_evidence": evidence,
            "profiles_differ": sum(player["profiles_differ_by_reporting_label"] for player in comparison["players"]),
        },
        indent=2,
    ))


if __name__ == "__main__":
    main()
