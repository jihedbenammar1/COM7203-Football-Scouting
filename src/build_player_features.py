"""Phase 2C player-match and player-season features for England 2017/18.

Appearances come from the Phase 2B participation table. Event counts are
attached to those rows. A confirmed appearance with no events stays in the
table with zeros. An unused substitute is not given an on-pitch denominator.
An unknown bench row stays uncertain.

Ratios with a zero denominator are None. Minutes played stay empty.
No per-90 rate, ranking, or weight is calculated.

Run from the repository root:

    py -3 src/build_player_features.py
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

import audit_england_events as events_audit
import build_player_participation as participation

REPO_ROOT = Path(__file__).resolve().parents[1]
PROCESSED = REPO_ROOT / "data" / "processed"
MATCH_CSV = PROCESSED / "phase2c_player_match_features.csv"
COORD_PATH = PROCESSED / "phase2c_player_match_coordinates.jsonl"
SEASON_CSV = PROCESSED / "phase2c_player_season_features.csv"
COHORT_CSV = PROCESSED / "phase2c_cohort_season_features.csv"
SUMMARY_PATH = PROCESSED / "phase2c_feature_summary.json"

PUBLISHED_DUEL_SUBTYPES = (
    "Air duel",
    "Ground attacking duel",
    "Ground defending duel",
    "Ground loose ball duel",
)

COUNT_FIELDS = (
    "event_count",
    "shot_count",
    "pass_attempts",
    "accurate_passes",
    "inaccurate_passes",
    "duel_count",
    "duel_air",
    "duel_ground_attacking",
    "duel_ground_defending",
    "duel_ground_loose",
    "duel_other_subtype",
    "keypass_tag_count",
    "assist_tag_count",
    "shot_events_with_goal_tag",
    "goal_tag_count",
)

MATCH_COLUMNS = [
    "match_id",
    "team_id",
    "player_id",
    "competition_id",
    "season_id",
    "participation_status",
    "participation_certainty",
    "exposure_class",
    "performance_comparable",
    "in_provisional_young_forward_cohort",
    "minutes_played",
    *COUNT_FIELDS,
    "pass_accuracy",
    "pass_accuracy_denominator",
    "shot_share_of_events",
    "shot_share_denominator",
    "keypass_by_event_type",
    "assist_by_event_type",
    "goal_tag_by_event_type",
    "shot_origin_count",
    "shot_origin_missing",
    "pass_start_count",
    "pass_end_count",
    "pass_end_missing",
    "quality_flags",
]

SEASON_COLUMNS = [
    "player_id",
    "season_id",
    "competition_id",
    "team_ids",
    "team_count",
    "in_provisional_young_forward_cohort",
    "confirmed_on_pitch_appearances",
    "zero_event_confirmed_appearances",
    "unknown_participation_rows",
    "unused_substitute_rows",
    "contradictory_rows",
    "no_on_pitch_exposure",
    *COUNT_FIELDS,
    "pass_accuracy",
    "pass_accuracy_denominator",
    "shot_share_of_events",
    "shot_share_denominator",
    "keypass_by_event_type",
    "assist_by_event_type",
    "goal_tag_by_event_type",
    "shot_origin_count",
    "pass_start_count",
    "pass_end_count",
    "quality_flags",
]


def _empty_counts() -> dict:
    return {
        "event_count": 0,
        "shot_count": 0,
        "pass_attempts": 0,
        "accurate_passes": 0,
        "inaccurate_passes": 0,
        "duel_count": 0,
        "duel_air": 0,
        "duel_ground_attacking": 0,
        "duel_ground_defending": 0,
        "duel_ground_loose": 0,
        "duel_other_subtype": 0,
        "keypass_tag_count": 0,
        "assist_tag_count": 0,
        "shot_events_with_goal_tag": 0,
        "goal_tag_count": 0,
        "keypass_by_type": Counter(),
        "assist_by_type": Counter(),
        "goal_tag_by_type": Counter(),
        "shot_origins": [],
        "pass_starts": [],
        "pass_ends": [],
        "shot_origin_missing": 0,
        "pass_end_missing": 0,
        "pass_both_accuracy_tags": 0,
        "pass_neither_accuracy_tag": 0,
    }


def _tag_ids(event: dict) -> set:
    tags = event.get("tags")
    if not isinstance(tags, list):
        return set()
    return {tag.get("id") for tag in tags if isinstance(tag, dict)}


def _point(value):
    if not isinstance(value, dict):
        return None
    x = value.get("x")
    y = value.get("y")
    if isinstance(x, bool) or isinstance(y, bool):
        return None
    if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
        return None
    return [x, y]


def _positions(event: dict) -> list:
    positions = event.get("positions")
    if not isinstance(positions, list):
        return []
    return positions


def ratio(numerator: int, denominator: int):
    """Return None when the denominator is zero. Never return zero for that case."""
    if denominator == 0:
        return None
    return numerator / denominator


def _counter_text(counts: Counter) -> str:
    if not counts:
        return ""
    return ";".join(f"{name}:{counts[name]}" for name in sorted(counts))


def _duel_field(subtype) -> str:
    return {
        "Air duel": "duel_air",
        "Ground attacking duel": "duel_ground_attacking",
        "Ground defending duel": "duel_ground_defending",
        "Ground loose ball duel": "duel_ground_loose",
    }.get(subtype, "duel_other_subtype")


def accumulate_event(bucket: dict, event: dict, tag_ids: dict[str, int]) -> None:
    """Add one event to a count bucket. One event updates one event-type family."""
    bucket["event_count"] += 1
    name = event.get("eventName")
    tags = _tag_ids(event)
    if name == "Shot":
        bucket["shot_count"] += 1
        origin = _point(_positions(event)[0]) if _positions(event) else None
        if origin is None:
            bucket["shot_origin_missing"] += 1
        else:
            bucket["shot_origins"].append(origin)
        if tag_ids["Goal"] in tags:
            bucket["shot_events_with_goal_tag"] += 1
    elif name == "Pass":
        bucket["pass_attempts"] += 1
        accurate = tag_ids["accurate"] in tags
        inaccurate = tag_ids["not accurate"] in tags
        if accurate and inaccurate:
            bucket["pass_both_accuracy_tags"] += 1
        elif accurate:
            bucket["accurate_passes"] += 1
        elif inaccurate:
            bucket["inaccurate_passes"] += 1
        else:
            bucket["pass_neither_accuracy_tag"] += 1
        points = _positions(event)
        start = _point(points[0]) if points else None
        end = _point(points[1]) if len(points) > 1 else None
        if start is not None:
            bucket["pass_starts"].append(start)
        if end is None:
            bucket["pass_end_missing"] += 1
        else:
            bucket["pass_ends"].append(end)
    elif name == "Duel":
        bucket["duel_count"] += 1
        bucket[_duel_field(event.get("subEventName"))] += 1
    if tag_ids["keyPass"] in tags:
        bucket["keypass_tag_count"] += 1
        bucket["keypass_by_type"][str(name)] += 1
    if tag_ids["assist"] in tags:
        bucket["assist_tag_count"] += 1
        bucket["assist_by_type"][str(name)] += 1
    if tag_ids["Goal"] in tags:
        bucket["goal_tag_count"] += 1
        bucket["goal_tag_by_type"][str(name)] += 1


def exposure_class(status: str) -> str:
    if status in {"started", "substitute_on"}:
        return "confirmed_on_pitch"
    if status == "unused_substitute":
        return "confirmed_unused"
    return "uncertain"


def _add_counts(total: dict, part: dict) -> None:
    for field in COUNT_FIELDS:
        total[field] += part[field]
    for kind in ("keypass_by_type", "assist_by_type", "goal_tag_by_type"):
        total[kind].update(part[kind])
    total["shot_origin_missing"] += part["shot_origin_missing"]
    total["pass_end_missing"] += part["pass_end_missing"]
    total["shot_origins"].extend(part["shot_origins"])
    total["pass_starts"].extend(part["pass_starts"])
    total["pass_ends"].extend(part["pass_ends"])


def _count_payload(bucket: dict) -> dict:
    accuracy = ratio(bucket["accurate_passes"], bucket["pass_attempts"])
    shot_share = ratio(bucket["shot_count"], bucket["event_count"])
    return {
        **{field: bucket[field] for field in COUNT_FIELDS},
        "pass_accuracy": accuracy,
        "pass_accuracy_denominator": bucket["pass_attempts"],
        "shot_share_of_events": shot_share,
        "shot_share_denominator": bucket["event_count"],
        "keypass_by_event_type": _counter_text(bucket["keypass_by_type"]),
        "assist_by_event_type": _counter_text(bucket["assist_by_type"]),
        "goal_tag_by_event_type": _counter_text(bucket["goal_tag_by_type"]),
        "shot_origin_count": len(bucket["shot_origins"]),
        "shot_origin_missing": bucket["shot_origin_missing"],
        "pass_start_count": len(bucket["pass_starts"]),
        "pass_end_count": len(bucket["pass_ends"]),
        "pass_end_missing": bucket["pass_end_missing"],
    }


def build_features(participation_rows: list[dict], events: list, tag_map: dict[int, str]) -> tuple[list[dict], list[dict], dict]:
    tag_ids = {
        label: events_audit.ids_for_label(tag_map, label)[0]
        for label in ("accurate", "not accurate", "keyPass", "assist", "Goal")
    }
    by_key = {}
    for row in participation_rows:
        key = (row["match_id"], row["team_id"], row["player_id"])
        if key in by_key:
            raise RuntimeError(f"Duplicate participation key {key}")
        by_key[key] = _empty_counts()
    player_zero = _empty_counts()
    orphans = Counter()
    for event in events:
        player_id = event.get("playerId")
        if player_id == 0:
            accumulate_event(player_zero, event, tag_ids)
            continue
        key = (event.get("matchId"), event.get("teamId"), player_id)
        bucket = by_key.get(key)
        if bucket is None:
            orphans[key] += 1
            continue
        accumulate_event(bucket, event, tag_ids)

    match_rows = []
    for row in participation_rows:
        key = (row["match_id"], row["team_id"], row["player_id"])
        bucket = by_key[key]
        status = row["participation_status"]
        exposure = exposure_class(status)
        flags = []
        if exposure == "confirmed_on_pitch" and bucket["event_count"] == 0:
            flags.append("confirmed_appearance_with_zero_events")
        if exposure == "confirmed_unused" and bucket["event_count"] > 0:
            flags.append("unused_row_has_events")
        if exposure == "uncertain" and bucket["event_count"] > 0:
            flags.append("unknown_row_has_events")
        if bucket["pass_both_accuracy_tags"] or bucket["pass_neither_accuracy_tag"]:
            flags.append("pass_accuracy_tags_not_a_partition")
        if bucket["duel_other_subtype"]:
            flags.append("duel_subtype_outside_published_map")
        if bucket["shot_origin_missing"] or bucket["pass_end_missing"]:
            flags.append("coordinate_missing")
        payload = _count_payload(bucket)
        payload.update(
            {
                "match_id": row["match_id"],
                "team_id": row["team_id"],
                "player_id": row["player_id"],
                "competition_id": row["competition_id"],
                "season_id": row["season_id"],
                "participation_status": status,
                "participation_certainty": row["participation_certainty"],
                "exposure_class": exposure,
                "performance_comparable": exposure == "confirmed_on_pitch",
                "in_provisional_young_forward_cohort": row["in_provisional_young_forward_cohort"],
                "minutes_played": None,
                "quality_flags": ";".join(flags),
                "_shot_origins": bucket["shot_origins"],
                "_pass_starts": bucket["pass_starts"],
                "_pass_ends": bucket["pass_ends"],
            }
        )
        match_rows.append(payload)
    match_rows.sort(key=lambda item: (item["match_id"], item["team_id"], item["player_id"]))
    season_rows = _season_rows(match_rows)
    summary = _summary(match_rows, season_rows, player_zero, orphans, len(events))
    unused_keys = {
        (row["match_id"], row["team_id"], row["player_id"])
        for row in match_rows
        if row["exposure_class"] == "confirmed_unused" and row["event_count"]
    }
    unused_names: Counter = Counter()
    for event in events:
        key = (event.get("matchId"), event.get("teamId"), event.get("playerId"))
        if key in unused_keys:
            unused_names[str(event.get("eventName"))] += 1
    summary["unused_row_event_names"] = _counter_text(unused_names)
    return match_rows, season_rows, summary


def _season_rows(match_rows: list[dict]) -> list[dict]:
    grouped: dict[tuple, list[dict]] = {}
    for row in match_rows:
        grouped.setdefault((row["player_id"], row["season_id"]), []).append(row)
    season_rows = []
    for (player_id, season_id), rows in sorted(grouped.items()):
        on_pitch = [row for row in rows if row["exposure_class"] == "confirmed_on_pitch"]
        bucket = _empty_counts()
        for row in on_pitch:
            for field in COUNT_FIELDS:
                bucket[field] += row[field]
            bucket["keypass_by_type"].update(_parse_counter(row["keypass_by_event_type"]))
            bucket["assist_by_type"].update(_parse_counter(row["assist_by_event_type"]))
            bucket["goal_tag_by_type"].update(_parse_counter(row["goal_tag_by_event_type"]))
            bucket["shot_origin_missing"] += row["shot_origin_missing"]
            bucket["pass_end_missing"] += row["pass_end_missing"]
        payload = _count_payload(bucket)
        # Coordinate lists are match-level. Season rows keep the counts only.
        payload["shot_origin_count"] = sum(row["shot_origin_count"] for row in on_pitch)
        payload["pass_start_count"] = sum(row["pass_start_count"] for row in on_pitch)
        payload["pass_end_count"] = sum(row["pass_end_count"] for row in on_pitch)
        flags = []
        if not on_pitch:
            flags.append("no_on_pitch_exposure")
        if any(row["exposure_class"] == "uncertain" for row in rows):
            flags.append("has_unknown_participation")
        if any(row["event_count"] == 0 and row["exposure_class"] == "confirmed_on_pitch" for row in rows):
            flags.append("has_zero_event_confirmed_appearance")
        if any(row["exposure_class"] == "confirmed_unused" and row["event_count"] for row in rows):
            flags.append("has_unused_row_with_events")
        if any(row["exposure_class"] == "uncertain" and row["event_count"] for row in rows):
            flags.append("has_unknown_row_with_events")
        season_rows.append(
            {
                "player_id": player_id,
                "season_id": season_id,
                "competition_id": rows[0]["competition_id"],
                "team_ids": ";".join(str(team_id) for team_id in sorted({row["team_id"] for row in rows})),
                "team_count": len({row["team_id"] for row in rows}),
                "in_provisional_young_forward_cohort": any(row["in_provisional_young_forward_cohort"] for row in rows),
                "confirmed_on_pitch_appearances": len(on_pitch),
                "zero_event_confirmed_appearances": sum(row["event_count"] == 0 for row in on_pitch),
                "unknown_participation_rows": sum(row["exposure_class"] == "uncertain" for row in rows),
                "unused_substitute_rows": sum(row["exposure_class"] == "confirmed_unused" for row in rows),
                "contradictory_rows": sum(row["participation_status"] == "contradictory" for row in rows),
                "no_on_pitch_exposure": not on_pitch,
                **payload,
                "quality_flags": ";".join(flags),
            }
        )
    return season_rows


def _merged_counter(rows: list[dict], field: str) -> str:
    counts: Counter = Counter()
    for row in rows:
        counts.update(_parse_counter(row[field]))
    return _counter_text(counts)


def _parse_counter(text: str) -> Counter:
    counts: Counter = Counter()
    if not text:
        return counts
    for part in text.split(";"):
        name, value = part.rsplit(":", 1)
        counts[name] = int(value)
    return counts


def _summary(match_rows, season_rows, player_zero, orphans, event_total) -> dict:
    def total(rows, field):
        return sum(row[field] for row in rows)

    on_pitch = [row for row in match_rows if row["exposure_class"] == "confirmed_on_pitch"]
    unused = [row for row in match_rows if row["exposure_class"] == "confirmed_unused"]
    unknown = [row for row in match_rows if row["exposure_class"] == "uncertain"]
    cohort_season = [row for row in season_rows if row["in_provisional_young_forward_cohort"]]
    attached = total(match_rows, "event_count")
    duel_parts = (
        total(match_rows, "duel_air")
        + total(match_rows, "duel_ground_attacking")
        + total(match_rows, "duel_ground_defending")
        + total(match_rows, "duel_ground_loose")
        + total(match_rows, "duel_other_subtype")
        + player_zero["duel_count"]
    )
    return {
        "audit": "phase_2c_player_features",
        "player_match_rows": len(match_rows),
        "player_season_rows": len(season_rows),
        "duplicate_match_keys": len(match_rows) - len({(row["match_id"], row["team_id"], row["player_id"]) for row in match_rows}),
        "minutes_played_populated": sum(row["minutes_played"] is not None for row in match_rows),
        "exposure_counts": {
            "confirmed_on_pitch": len(on_pitch),
            "confirmed_unused": len(unused),
            "uncertain": len(unknown),
        },
        "confirmed_on_pitch_with_zero_events": sum(row["event_count"] == 0 for row in on_pitch),
        "confirmed_on_pitch_event_count": total(on_pitch, "event_count"),
        "unused_rows_with_events": sum(row["event_count"] > 0 for row in unused),
        "unused_row_event_count": sum(row["event_count"] for row in unused),
        "unused_rows_with_events_detail": [
            {
                "match_id": row["match_id"],
                "team_id": row["team_id"],
                "player_id": row["player_id"],
                "event_count": row["event_count"],
                "in_provisional_young_forward_cohort": row["in_provisional_young_forward_cohort"],
            }
            for row in unused
            if row["event_count"] > 0
        ],
        "unknown_rows_with_events": sum(row["event_count"] > 0 for row in unknown),
        "unknown_row_event_count": sum(row["event_count"] for row in unknown),
        "unknown_rows_marked_unused": sum(row["participation_status"] == "unused_substitute" and row["exposure_class"] == "uncertain" for row in match_rows),
        "event_reconciliation": {
            "events_in_file": event_total,
            "events_on_participation_rows": attached,
            "player_id_zero_events": player_zero["event_count"],
            "orphan_events": sum(orphans.values()),
            "balance": attached + player_zero["event_count"] + sum(orphans.values()),
        },
        "league_totals_including_player_zero": {
            "shots": total(match_rows, "shot_count") + player_zero["shot_count"],
            "passes": total(match_rows, "pass_attempts") + player_zero["pass_attempts"],
            "accurate_passes": total(match_rows, "accurate_passes") + player_zero["accurate_passes"],
            "inaccurate_passes": total(match_rows, "inaccurate_passes") + player_zero["inaccurate_passes"],
            "duels": total(match_rows, "duel_count") + player_zero["duel_count"],
            "duel_subtype_sum": duel_parts,
            "keypass_tags": total(match_rows, "keypass_tag_count") + player_zero["keypass_tag_count"],
            "assist_tags": total(match_rows, "assist_tag_count") + player_zero["assist_tag_count"],
            "goal_tags": total(match_rows, "goal_tag_count") + player_zero["goal_tag_count"],
            "shot_events_with_goal_tag": total(match_rows, "shot_events_with_goal_tag") + player_zero["shot_events_with_goal_tag"],
            "goal_tag_by_event_type": _counter_text(player_zero["goal_tag_by_type"] + sum(( _parse_counter(row["goal_tag_by_event_type"]) for row in match_rows), Counter())),
        },
        "attributed_keypass_by_event_type": _merged_counter(match_rows, "keypass_by_event_type"),
        "attributed_assist_by_event_type": _merged_counter(match_rows, "assist_by_event_type"),
        "attributed_goal_tag_by_event_type": _merged_counter(match_rows, "goal_tag_by_event_type"),
        "pass_partition_failures": sum(row["accurate_passes"] + row["inaccurate_passes"] != row["pass_attempts"] for row in match_rows),
        "negative_counts": sum(any(row[field] < 0 for field in COUNT_FIELDS) for row in match_rows),
        "undefined_accuracy_stored_as_zero": sum(row["pass_attempts"] == 0 and row["pass_accuracy"] == 0 for row in match_rows),
        "cohort_season": {
            "players": len(cohort_season),
            "with_confirmed_on_pitch": sum(row["confirmed_on_pitch_appearances"] > 0 for row in cohort_season),
            "no_on_pitch_exposure": sum(row["no_on_pitch_exposure"] for row in cohort_season),
            "on_pitch_events": sum(row["event_count"] for row in cohort_season),
            "on_pitch_shots": sum(row["shot_count"] for row in cohort_season),
            "on_pitch_passes": sum(row["pass_attempts"] for row in cohort_season),
            "on_pitch_accurate_passes": sum(row["accurate_passes"] for row in cohort_season),
            "on_pitch_duels": sum(row["duel_count"] for row in cohort_season),
            "on_pitch_assist_tags": sum(row["assist_tag_count"] for row in cohort_season),
            "on_pitch_keypass_tags": sum(row["keypass_tag_count"] for row in cohort_season),
            "confirmed_appearance_counts": sorted(row["confirmed_on_pitch_appearances"] for row in cohort_season),
            "players_with_more_than_one_team": sum(row["team_count"] > 1 for row in cohort_season),
        },
        "player_zero_excluded_from_players": {
            "events": player_zero["event_count"],
            "shots": player_zero["shot_count"],
            "passes": player_zero["pass_attempts"],
            "duels": player_zero["duel_count"],
        },
    }


def _csv_value(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        return format(value, ".10f").rstrip("0").rstrip(".")
    return str(value)


def _write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: _csv_value(row.get(key)) for key in columns})


def write_outputs(match_rows: list[dict], season_rows: list[dict], summary: dict) -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    _write_csv(MATCH_CSV, MATCH_COLUMNS, match_rows)
    _write_csv(SEASON_CSV, SEASON_COLUMNS, season_rows)
    _write_csv(COHORT_CSV, SEASON_COLUMNS, [row for row in season_rows if row["in_provisional_young_forward_cohort"]])
    with COORD_PATH.open("w", encoding="utf-8", newline="\n") as handle:
        for row in match_rows:
            if not (row["_shot_origins"] or row["_pass_starts"] or row["_pass_ends"]):
                continue
            handle.write(json.dumps(
                {
                    "match_id": row["match_id"],
                    "team_id": row["team_id"],
                    "player_id": row["player_id"],
                    "shot_origins": row["_shot_origins"],
                    "pass_starts": row["_pass_starts"],
                    "pass_ends": row["_pass_ends"],
                },
                separators=(",", ":"),
            ) + "\n")
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")


def main() -> None:
    _matches, _players, events = participation.load_inputs()
    participation_rows, _participation_summary = participation.build_rows(_matches, _players, events)
    tag_map = events_audit.load_tag_name_map(participation.RAW_DIR / "tags2name.csv")
    match_rows, season_rows, summary = build_features(participation_rows, events, tag_map)
    write_outputs(match_rows, season_rows, summary)
    print(json.dumps(summary, indent=2))
    print(f"\nWrote {MATCH_CSV}")


if __name__ == "__main__":
    main()
