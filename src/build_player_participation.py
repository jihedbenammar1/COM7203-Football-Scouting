"""Phase 2B player-match participation table for the English first division.

Participation comes from match metadata: starting lineup, bench, and
substitution rows. Event counts are attached afterwards so a missing event
cannot be read as proof that a player stayed off the pitch.

The table does not estimate minutes played and does not calculate per-90
rates. A substitution minute is the integer stored on that substitution row.
A non-zero redCards value is the stored card field, not an exit time.

Run from the repository root:

    py -3 src/build_player_participation.py

Outputs are written under data/processed/ and are gitignored.
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import audit_wyscout as meta

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = meta.RAW_DIR
EVENTS_PATH = RAW_DIR / "events_England.json"
TABLE_PATH = REPO_ROOT / "data" / "processed" / "phase2b_player_match_participation.csv"
SUMMARY_PATH = REPO_ROOT / "data" / "processed" / "phase2b_participation_summary.json"

COLUMNS = [
    "match_id",
    "team_id",
    "player_id",
    "competition_id",
    "season_id",
    "match_date_utc",
    "side",
    "in_starting_lineup",
    "on_bench",
    "entered_as_substitute",
    "unused_substitute",
    "participation_status",
    "participation_certainty",
    "observed_entry_minute",
    "observed_substitution_exit_minute",
    "observed_red_card_field",
    "minutes_played",
    "substitution_list_status",
    "evidence",
    "quality_flags",
    "event_count",
    "on_pitch_with_zero_events",
    "in_provisional_young_forward_cohort",
    "cohort_role",
    "age_completed_years_on_2017_08_01",
]


def _blank_player(player_id) -> dict:
    return {
        "player_id": player_id,
        "in_starting_lineup": False,
        "on_bench": False,
        "entered_as_substitute": False,
        "entry_minutes": [],
        "exit_minutes": [],
        "red_values": [],
        "red_on_bench": False,
        "evidence": set(),
        "flags": set(),
    }


def _minute_or_none(value):
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


def classify_team_match(block: dict) -> tuple[list[dict], dict]:
    """Classify one team inside one match. Returns player records and source counts.

    ``unused_substitute`` is true only when a real substitution list exists and
    the player is on the bench, not in the lineup, and not playerIn.
    A substitution list stored as the string ``null`` leaves those bench
    players as ``unknown_bench``.
    """
    formation = block.get("formation") if isinstance(block.get("formation"), dict) else {}
    raw_subs = formation.get("substitutions") if isinstance(formation, dict) else None
    if raw_subs == "null":
        list_status = "string_null"
        subs: list[dict] = []
    elif isinstance(raw_subs, list):
        list_status = "list"
        subs = [row for row in raw_subs if isinstance(row, dict)]
    elif raw_subs is None:
        list_status = "missing"
        subs = []
    else:
        list_status = "other"
        subs = []

    players: dict = {}

    def slot(player_id) -> dict:
        if player_id not in players:
            players[player_id] = _blank_player(player_id)
        return players[player_id]

    for row in meta.formation_rows(block, "lineup"):
        player_id = row.get("playerId")
        if player_id is None:
            continue
        record = slot(player_id)
        if record["in_starting_lineup"]:
            record["flags"].add("duplicate_lineup_id")
        record["in_starting_lineup"] = True
        record["evidence"].add("lineup")
        red = meta.card_count(row.get("redCards"))
        if red not in (None, 0):
            record["red_values"].append(red)

    lineup_ids = {player_id for player_id, record in players.items() if record["in_starting_lineup"]}
    bench_ids = []
    for row in meta.formation_rows(block, "bench"):
        player_id = row.get("playerId")
        if player_id is None:
            continue
        bench_ids.append(player_id)
        record = slot(player_id)
        if record["on_bench"]:
            record["flags"].add("duplicate_bench_id")
        record["on_bench"] = True
        record["evidence"].add("bench")
        if player_id in lineup_ids:
            record["flags"].add("in_lineup_and_bench")
        red = meta.card_count(row.get("redCards"))
        if red not in (None, 0):
            record["red_values"].append(red)
            record["red_on_bench"] = True
            record["flags"].add("red_card_field_on_bench_row")

    incoming = []
    outgoing = []
    late_rows = 0
    non_int_minutes = 0
    for row in subs:
        player_in = row.get("playerIn")
        player_out = row.get("playerOut")
        minute = _minute_or_none(row.get("minute"))
        if minute is None:
            non_int_minutes += 1
        elif minute > 90:
            late_rows += 1
        if player_in is not None:
            incoming.append(player_in)
            record = slot(player_in)
            record["entered_as_substitute"] = True
            record["evidence"].add("substitution_in")
            if minute is None:
                record["flags"].add("substitution_minute_not_int")
            else:
                record["entry_minutes"].append(minute)
                if minute > 90:
                    record["flags"].add("substitution_after_minute_90")
            if player_in not in bench_ids:
                record["flags"].add("player_in_not_on_bench")
            if player_in in lineup_ids:
                record["flags"].add("player_in_already_in_lineup")
        if player_out is not None:
            outgoing.append(player_out)
            record = slot(player_out)
            record["evidence"].add("substitution_out")
            if minute is None:
                record["flags"].add("substitution_minute_not_int")
            else:
                record["exit_minutes"].append(minute)
                if minute > 90:
                    record["flags"].add("substitution_after_minute_90")
            if player_out not in lineup_ids and player_out not in incoming:
                record["flags"].add("player_out_not_in_lineup")

    incoming_set = set(incoming)
    outgoing_set = set(outgoing)
    chained_ids = incoming_set & outgoing_set
    if len(incoming) != len(incoming_set):
        for player_id in incoming:
            if incoming.count(player_id) > 1:
                slot(player_id)["flags"].add("same_player_subbed_on_twice")
    if len(outgoing) != len(outgoing_set):
        for player_id in outgoing:
            if outgoing.count(player_id) > 1:
                slot(player_id)["flags"].add("same_player_subbed_off_twice")

    classified = []
    for player_id, record in players.items():
        if player_id in chained_ids:
            record["flags"].add("chained_substitution")
        if list_status == "string_null":
            record["flags"].add("substitution_list_null")
            if record["in_starting_lineup"]:
                record["flags"].add("exit_unknown_because_substitution_list_null")
        if record["in_starting_lineup"] and record["red_values"] and player_id not in outgoing_set:
            record["flags"].add("red_card_not_subbed_off")
        entry = sorted(record["entry_minutes"])
        exit_minutes = sorted(record["exit_minutes"])
        if len(entry) > 1:
            record["flags"].add("multiple_entry_minutes")
        if len(exit_minutes) > 1:
            record["flags"].add("multiple_exit_minutes")
        if entry and exit_minutes and exit_minutes[0] < entry[0]:
            record["flags"].add("exit_before_entry")
        reds = record["red_values"]
        if len(set(reds)) > 1:
            record["flags"].add("conflicting_red_card_fields")

        unused = (
            record["on_bench"]
            and not record["in_starting_lineup"]
            and not record["entered_as_substitute"]
            and list_status == "list"
        )
        unknown_bench = (
            record["on_bench"]
            and not record["in_starting_lineup"]
            and not record["entered_as_substitute"]
            and list_status != "list"
        )
        hard_conflict = bool(
            record["flags"]
            & {
                "in_lineup_and_bench",
                "player_in_already_in_lineup",
                "player_out_not_in_lineup",
                "duplicate_lineup_id",
                "duplicate_bench_id",
                "same_player_subbed_on_twice",
                "same_player_subbed_off_twice",
                "exit_before_entry",
                "player_in_not_on_bench",
            }
        )
        if unknown_bench:
            status = "unknown_bench"
        elif record["entered_as_substitute"] and not record["in_starting_lineup"]:
            status = "substitute_on"
        elif record["in_starting_lineup"] and not record["entered_as_substitute"]:
            status = "started"
        elif unused:
            status = "unused_substitute"
        else:
            status = "contradictory"
            hard_conflict = True

        if hard_conflict and status != "unknown_bench":
            status = "contradictory"

        on_pitch = status in {"started", "substitute_on"} or (
            record["in_starting_lineup"] or record["entered_as_substitute"]
        )
        if status == "contradictory":
            certainty = "uncertain"
        elif status == "unknown_bench":
            certainty = "uncertain"
        elif status == "unused_substitute":
            certainty = "confirmed_unused"
        elif on_pitch:
            certainty = "confirmed_on_pitch"
        else:
            certainty = "uncertain"

        classified.append(
            {
                "player_id": player_id,
                "in_starting_lineup": record["in_starting_lineup"],
                "on_bench": record["on_bench"],
                "entered_as_substitute": record["entered_as_substitute"],
                "unused_substitute": unused and status == "unused_substitute",
                "participation_status": status,
                "participation_certainty": certainty,
                "observed_entry_minute": entry[0] if entry else None,
                "observed_substitution_exit_minute": exit_minutes[0] if exit_minutes else None,
                "observed_red_card_field": reds[0] if reds else None,
                "evidence": ";".join(sorted(record["evidence"])),
                "quality_flags": ";".join(sorted(record["flags"])),
                "flags": set(record["flags"]),
            }
        )

    source = {
        "substitution_list_status": list_status,
        "substitution_rows": len(subs),
        "substitution_rows_minute_over_90": late_rows,
        "substitution_rows_minute_not_int": non_int_minutes,
        "chained_player_ids": len(chained_ids),
        "lineup_rows": len(lineup_ids),
        "bench_rows": len(bench_ids),
    }
    return classified, source


def _cohort_fields(player: dict | None) -> tuple[bool, str, int | None]:
    if player is None:
        return False, "", None
    role = player.get("role") if isinstance(player.get("role"), dict) else {}
    role_name = role.get("name") or ""
    birth = meta.parse_iso_date(player.get("birthDate"))
    age = meta.completed_years(birth, meta.AGE_REFERENCE) if birth is not None else None
    in_cohort = role_name == "Forward" and age is not None and meta.is_young(age)
    return in_cohort, role_name, age


def _event_counts(events: list) -> tuple[dict[tuple, int], dict]:
    counts: dict[tuple, int] = Counter()
    player_zero = 0
    missing_ids = 0
    for event in events:
        match_id = event.get("matchId")
        team_id = event.get("teamId")
        player_id = event.get("playerId")
        if player_id == 0:
            player_zero += 1
            continue
        if match_id is None or team_id is None or player_id is None:
            missing_ids += 1
            continue
        counts[(match_id, team_id, player_id)] += 1
    return counts, {"player_id_zero_events": player_zero, "events_missing_ids": missing_ids}


def build_rows(matches: list[dict], players_by_id: dict, events: list) -> tuple[list[dict], dict]:
    """Build the full England participation table, then attach event counts."""
    event_counts, event_meta = _event_counts(events)
    rows = []
    source_totals = Counter()
    team_matches_null = []
    team_matches_chained = []
    for match in matches:
        match_id = match.get("wyId")
        competition_id = match.get("competitionId")
        season_id = match.get("seasonId")
        match_date = match.get("dateutc")
        for block in meta.team_blocks(match):
            team_id = block.get("teamId")
            classified, source = classify_team_match(block)
            source_totals["team_matches"] += 1
            source_totals["substitution_rows"] += source["substitution_rows"]
            source_totals["substitution_rows_minute_over_90"] += source["substitution_rows_minute_over_90"]
            source_totals["substitution_rows_minute_not_int"] += source["substitution_rows_minute_not_int"]
            source_totals["lineup_memberships"] += source["lineup_rows"]
            source_totals["bench_memberships"] += source["bench_rows"]
            if source["substitution_list_status"] == "string_null":
                team_matches_null.append({"match_id": match_id, "team_id": team_id})
            if source["chained_player_ids"]:
                team_matches_chained.append(
                    {
                        "match_id": match_id,
                        "team_id": team_id,
                        "chained_players": source["chained_player_ids"],
                    }
                )
                source_totals["chained_players"] += source["chained_player_ids"]
            for item in classified:
                player = players_by_id.get(item["player_id"])
                in_cohort, role_name, age = _cohort_fields(player)
                flags = set(item["flags"])
                if player is None:
                    flags.add("missing_player_record")
                event_count = event_counts.pop((match_id, team_id, item["player_id"]), 0)
                on_pitch = item["participation_certainty"] == "confirmed_on_pitch" or item[
                    "participation_status"
                ] in {"started", "substitute_on"}
                zero_events = bool(on_pitch and event_count == 0 and item["participation_status"] != "contradictory")
                if item["participation_status"] == "contradictory" and (
                    item["in_starting_lineup"] or item["entered_as_substitute"]
                ) and event_count == 0:
                    zero_events = True
                    flags.add("on_pitch_evidence_with_zero_events")
                if zero_events:
                    flags.add("on_pitch_with_zero_events")
                rows.append(
                    {
                        "match_id": match_id,
                        "team_id": team_id,
                        "player_id": item["player_id"],
                        "competition_id": competition_id,
                        "season_id": season_id,
                        "match_date_utc": match_date,
                        "side": block.get("side"),
                        "in_starting_lineup": item["in_starting_lineup"],
                        "on_bench": item["on_bench"],
                        "entered_as_substitute": item["entered_as_substitute"],
                        "unused_substitute": item["unused_substitute"],
                        "participation_status": item["participation_status"],
                        "participation_certainty": item["participation_certainty"],
                        "observed_entry_minute": item["observed_entry_minute"],
                        "observed_substitution_exit_minute": item["observed_substitution_exit_minute"],
                        "observed_red_card_field": item["observed_red_card_field"],
                        "minutes_played": None,
                        "substitution_list_status": source["substitution_list_status"],
                        "evidence": item["evidence"],
                        "quality_flags": ";".join(sorted(flags)),
                        "event_count": event_count,
                        "on_pitch_with_zero_events": zero_events,
                        "in_provisional_young_forward_cohort": in_cohort,
                        "cohort_role": role_name,
                        "age_completed_years_on_2017_08_01": age,
                    }
                )
    rows.sort(key=lambda row: (row["match_id"], row["team_id"], row["player_id"]))
    orphan_events = [
        {"match_id": match_id, "team_id": team_id, "player_id": player_id, "event_count": count}
        for (match_id, team_id, player_id), count in sorted(event_counts.items())
    ]
    summary = _summarise(rows, source_totals, team_matches_null, team_matches_chained, orphan_events, event_meta, len(events))
    return rows, summary


def _summarise(rows, source_totals, null_teams, chained, orphan_events, event_meta, event_total) -> dict:
    status = Counter(row["participation_status"] for row in rows)
    certainty = Counter(row["participation_certainty"] for row in rows)
    flags = Counter()
    for row in rows:
        for flag in filter(None, row["quality_flags"].split(";")):
            flags[flag] += 1
    keys = [(row["match_id"], row["team_id"], row["player_id"]) for row in rows]
    cohort_rows = [row for row in rows if row["in_provisional_young_forward_cohort"]]
    by_player: dict[int, set] = defaultdict(set)
    for row in cohort_rows:
        by_player[row["player_id"]].add(row["participation_status"])
    bench_only = []
    on_pitch = []
    unknown_only = []
    for player_id, statuses in sorted(by_player.items()):
        confirmed = statuses & {"started", "substitute_on"}
        if confirmed:
            on_pitch.append(player_id)
        elif statuses <= {"unused_substitute"}:
            bench_only.append(player_id)
        elif "unknown_bench" in statuses or "contradictory" in statuses:
            unknown_only.append(player_id)
        else:
            unknown_only.append(player_id)
    cohort_event_players = {
        row["player_id"]
        for row in cohort_rows
        if row["event_count"] > 0
    }
    cohort_unknown_players = {
        row["player_id"]
        for row in cohort_rows
        if row["participation_status"] == "unknown_bench"
    }
    attached = sum(row["event_count"] for row in rows)
    return {
        "audit": "phase_2b_player_match_participation",
        "rows": len(rows),
        "unique_match_team_player_keys": len(set(keys)),
        "duplicate_keys": len(keys) - len(set(keys)),
        "matches": len({row["match_id"] for row in rows}),
        "competition_ids": dict(Counter(str(row["competition_id"]) for row in rows)),
        "season_ids": dict(Counter(str(row["season_id"]) for row in rows)),
        "status_counts": dict(status),
        "certainty_counts": dict(certainty),
        "source_totals": dict(source_totals),
        "substitution_list_null_team_matches": null_teams,
        "chained_substitution_team_matches": chained,
        "flag_counts": dict(flags),
        "minutes_played_populated": sum(row["minutes_played"] is not None for row in rows),
        "confirmed_on_pitch_with_zero_events": sum(bool(row["on_pitch_with_zero_events"]) for row in rows),
        "unused_substitute_rows": status.get("unused_substitute", 0),
        "unknown_bench_rows": status.get("unknown_bench", 0),
        "event_reconciliation": {
            "events_in_file": event_total,
            "events_attached_to_participation_rows": attached,
            "player_id_zero_events_excluded": event_meta["player_id_zero_events"],
            "events_missing_ids": event_meta["events_missing_ids"],
            "orphan_event_groups": len(orphan_events),
            "orphan_events": sum(item["event_count"] for item in orphan_events),
            "orphan_examples": orphan_events[:10],
            "balance": attached + event_meta["player_id_zero_events"] + event_meta["events_missing_ids"] + sum(item["event_count"] for item in orphan_events),
        },
        "provisional_young_forward_cohort": {
            "age_rule": "completed years 18 to 23 on 2017-08-01; role.name Forward; any squad row",
            "players": len(by_player),
            "players_with_a_confirmed_on_pitch_row": len(on_pitch),
            "players_unused_substitute_only": len(bench_only),
            "players_not_resolved_to_those_two": unknown_only,
            "players_with_at_least_one_event": len(cohort_event_players),
            "on_pitch_players_with_no_events": sorted(set(on_pitch) - cohort_event_players),
            "unused_only_players_with_an_event": sorted(set(bench_only) & cohort_event_players),
            "rows": len(cohort_rows),
            "on_pitch_rows_with_zero_events": sum(
                bool(row["on_pitch_with_zero_events"]) for row in cohort_rows
            ),
            "unknown_bench_rows": sum(
                row["participation_status"] == "unknown_bench" for row in cohort_rows
            ),
            "players_with_an_unknown_bench_row": len(cohort_unknown_players),
            "unknown_bench_players_also_confirmed_on_pitch": sorted(
                set(cohort_unknown_players) & set(on_pitch)
            ),
        },
        "interpretation_notes": {
            "substitution_after_minute_90_player_flags": flags.get("substitution_after_minute_90", 0),
            "substitution_after_minute_90_source_rows": source_totals["substitution_rows_minute_over_90"],
            "late_flag_note": (
                "A substitution after minute 90 flags both the player coming on and the "
                "player going off, so player-row flags are twice the source substitution rows."
            ),
            "zero_event_note": (
                "On-pitch with zero events is a match-level fact. It does not remove the "
                "player from the seasonal on-pitch cohort."
            ),
        },
    }


def _csv_value(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def write_outputs(rows: list[dict], summary: dict) -> None:
    TABLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with TABLE_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: _csv_value(row.get(key)) for key in COLUMNS})
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")


def load_inputs() -> tuple[list[dict], dict, list]:
    _matches_by_file, _hashes = meta.load_matches_zip(RAW_DIR / "matches.zip")
    matches = _matches_by_file[meta.ENGLAND_MEMBER]
    players, _dupes = meta.index_by_wyid(meta.load_json(RAW_DIR / "players.json"))
    events = json.loads(EVENTS_PATH.read_text(encoding="utf-8"))
    if not isinstance(events, list):
        raise RuntimeError("England events root is not a list.")
    return matches, players, events


def main() -> None:
    matches, players, events = load_inputs()
    rows, summary = build_rows(matches, players, events)
    write_outputs(rows, summary)
    print(json.dumps(summary, indent=2))
    print(f"\nWrote {TABLE_PATH}")
    print(f"Wrote {SUMMARY_PATH}")


if __name__ == "__main__":
    main()
