"""Phase 1B audit of England events from the Figshare events archive.

Reads local files only. It does not download and it does not modify
``events.zip``. Only ``events_England.json`` is parsed. No third-party
packages are required.

Run from the repository root:

    py -3 src/audit_england_events.py

Metric names are taken from ``eventid2name.csv`` and ``tags2name.csv``.
The script counts events that carry those published labels. It does not
define a new formula for expected goals, market value, or minutes per 90.
"""

from __future__ import annotations

import csv
import json
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import audit_wyscout as meta

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = meta.RAW_DIR
EVENTS_ZIP = RAW_DIR / "events.zip"
ENGLAND_EVENTS_NAME = "events_England.json"
ENGLAND_EVENTS_PATH = RAW_DIR / ENGLAND_EVENTS_NAME
SUMMARY_PATH = REPO_ROOT / "data" / "processed" / "phase1b_england_events_summary.json"

EXPECTED_ZIP_BYTES = 77_323_413
EXPECTED_ZIP_MD5 = "7c20e8647e7eda58d7838a0c7b1ec6ab"

# Labels as published in the Figshare name maps. Ids are resolved from those files.
EVENT_LABELS = ("Shot", "Pass", "Duel")
TAG_LABELS = (
    "accurate",
    "not accurate",
    "assist",
    "keyPass",
    "Goal",
    "red_card",
    "yellow_card",
    "second_yellow_card",
)


def load_event_name_map(path: Path) -> dict[tuple[int, int], tuple[str, str]]:
    mapping: dict[tuple[int, int], tuple[str, str]] = {}
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            pair = (int(row["event"]), int(row["subevent"]))
            mapping[pair] = (row["event_label"], row["subevent_label"])
    return mapping


def load_tag_name_map(path: Path) -> dict[int, str]:
    mapping: dict[int, str] = {}
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            mapping[int(row["Tag"])] = row["Label"]
    return mapping


def ids_for_label(tag_map: dict[int, str], label: str) -> list[int]:
    return sorted(tag_id for tag_id, name in tag_map.items() if name == label)


def zip_member_listing(path: Path) -> list[dict]:
    with zipfile.ZipFile(path) as archive:
        return [
            {
                "name": info.filename,
                "uncompressed_bytes": info.file_size,
                "compressed_bytes": info.compress_size,
            }
            for info in archive.infolist()
            if not info.is_dir()
        ]


def england_match_context(matches: list[dict]) -> dict:
    """Squad and team ids for each England match, plus stored card minutes."""
    match_ids = set()
    teams_by_match: dict[int, set] = {}
    squad_by_match: dict[int, set] = {}
    stored_cards: dict[tuple[int, int], dict] = {}
    for match in matches:
        match_id = match.get("wyId")
        match_ids.add(match_id)
        team_ids: set = set()
        squad: set = set()
        for block in meta.team_blocks(match):
            team_ids.add(block.get("teamId"))
            for group in ("lineup", "bench"):
                for row in meta.formation_rows(block, group):
                    player_id = row.get("playerId")
                    squad.add(player_id)
                    stored_cards[(match_id, player_id)] = {
                        "red": meta.card_count(row.get("redCards")),
                        "yellow": meta.card_count(row.get("yellowCards")),
                        "group": group,
                    }
            for row in meta.formation_rows(block, "substitutions"):
                squad.add(row.get("playerIn"))
                squad.add(row.get("playerOut"))
        squad.discard(None)
        teams_by_match[match_id] = team_ids
        squad_by_match[match_id] = squad
    return {
        "match_ids": match_ids,
        "teams_by_match": teams_by_match,
        "squad_by_match": squad_by_match,
        "stored_cards": stored_cards,
    }


def reference_young_forward_ids(players_by_id: dict, appearances: dict[str, set]) -> dict[str, set]:
    """Same rule as Phase 1A: squad forwards aged 18–23 on 1 August 2017."""
    young: set = set()
    for player_id in appearances["squad"]:
        player = players_by_id.get(player_id)
        if player is None:
            continue
        role = player.get("role") if isinstance(player.get("role"), dict) else {}
        if role.get("name") != "Forward":
            continue
        birth = meta.parse_iso_date(player.get("birthDate"))
        if birth is None:
            continue
        if meta.is_young(meta.completed_years(birth, meta.AGE_REFERENCE)):
            young.add(player_id)
    started = appearances["started"]
    subbed = appearances["subbed_on"]
    return {
        "all": young,
        "bench_only": young - started - subbed,
        "on_pitch_from_squad_lists": young & (started | subbed),
    }


def _in_unit_interval(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and 0 <= value <= 100


def _median(values: list[float]) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def _clock_minute(period: str, event_sec) -> float | None:
    """Nominal match minute. 1H uses eventSec/60. Later periods add 45.

    This is a comparison device for the stored card field, not a minutes model.
    The paper describes eventSec as seconds from the start of the current half.
    """
    if not isinstance(event_sec, (int, float)) or isinstance(event_sec, bool):
        return None
    offset = {"1H": 0, "2H": 45, "E1": 90, "E2": 105, "P": 120}.get(period)
    if offset is None:
        return None
    return offset + (event_sec / 60.0)


def audit_events(events: list, context: dict, players: set, teams: set, event_map, tag_map) -> dict:
    label_to_event_ids: dict[str, set[int]] = defaultdict(set)
    for (event_id, _sub_id), (event_label, _sub_label) in event_map.items():
        label_to_event_ids[event_label].add(event_id)
    tag_id = {label: ids_for_label(tag_map, label) for label in TAG_LABELS}
    single_tag = {}
    for label, found in tag_id.items():
        if len(found) != 1:
            raise RuntimeError(f"Tag label {label!r} resolved to {found}, expected one id.")
        single_tag[label] = found[0]

    accurate_id = single_tag["accurate"]
    inaccurate_id = single_tag["not accurate"]
    assist_id = single_tag["assist"]
    key_pass_id = single_tag["keyPass"]
    goal_id = single_tag["Goal"]
    own_goal_id = ids_for_label(tag_map, "own_goal")
    if len(own_goal_id) != 1:
        raise RuntimeError(f"own_goal tag resolved to {own_goal_id}")
    own_goal_id = own_goal_id[0]
    red_id = single_tag["red_card"]
    yellow_id = single_tag["yellow_card"]
    second_yellow_id = single_tag["second_yellow_card"]

    keys_union: set[str] = set()
    missing_key = Counter()
    type_counts: dict[str, Counter] = defaultdict(Counter)
    event_names = Counter()
    periods = Counter()
    subevent_for_focus = Counter()
    tag_id_counts = Counter()
    unknown_tag_ids = Counter()
    tag_key_sets = Counter()
    position_lengths = Counter()
    position_key_sets = Counter()

    duplicate_ids = 0
    seen_ids: set = set()
    null_ids = 0
    bad_event_sec = Counter()
    pair_not_in_map = 0
    name_disagrees_with_map = 0
    outside_coord = 0
    non_numeric_coord = 0
    missing_coord = 0
    player_missing = 0
    player_not_in_file = Counter()
    team_not_in_file = 0
    team_not_in_match = 0
    player_not_in_squad = 0
    match_not_in_england = Counter()
    events_per_match = Counter()

    both_accuracy = 0
    neither_accuracy_on_pass = 0
    metric = Counter()
    empty_subtype_by_name = Counter()
    player_zero_by_name = Counter()
    player_zero_duel_subtype = Counter()
    own_goal_tag_by_name = Counter()
    single_position_by_name = Counter()
    goal_tag_by_name = Counter()
    assist_tag_by_name = Counter()
    key_pass_tag_by_name = Counter()
    half_max: dict[tuple, float] = {}
    whistle_max: dict[tuple, float] = {}
    periods_seen: set[tuple] = set()
    card_tag_events = {"red_card": [], "yellow_card": [], "second_yellow_card": []}

    focus_pair_counts = Counter()

    for event in events:
        if not isinstance(event, dict):
            missing_key["<not an object>"] += 1
            continue
        keys_union.update(event.keys())
        for key in (
            "eventId",
            "subEventId",
            "eventName",
            "subEventName",
            "tags",
            "playerId",
            "positions",
            "matchId",
            "teamId",
            "matchPeriod",
            "eventSec",
            "id",
        ):
            if key not in event:
                missing_key[key] += 1
            else:
                type_counts[key][meta.kind_name(event.get(key))] += 1

        event_id_value = event.get("id")
        if event_id_value in seen_ids:
            duplicate_ids += 1
        elif event_id_value is None:
            null_ids += 1
        else:
            seen_ids.add(event_id_value)

        event_name = event.get("eventName")
        sub_name = event.get("subEventName")
        event_names[event_name] += 1
        period = event.get("matchPeriod")
        periods[period] += 1
        if event_name in EVENT_LABELS:
            subevent_for_focus[(event_name, sub_name)] += 1

        pair = (event.get("eventId"), event.get("subEventId"))
        mapped = event_map.get(pair) if isinstance(pair[0], int) and isinstance(pair[1], int) else None
        if mapped is None:
            pair_not_in_map += 1
        elif mapped != (event_name, sub_name):
            name_disagrees_with_map += 1

        tag_ids = []
        tags = event.get("tags")
        if isinstance(tags, list):
            for tag in tags:
                if isinstance(tag, dict):
                    tag_key_sets[tuple(sorted(tag.keys()))] += 1
                    tag_value = tag.get("id")
                    tag_ids.append(tag_value)
                    tag_id_counts[tag_value] += 1
                    if tag_value not in tag_map:
                        unknown_tag_ids[tag_value] += 1
                else:
                    tag_key_sets[("<not an object>",)] += 1
        else:
            missing_key["tags_not_list"] += 1

        positions = event.get("positions")
        if event.get("subEventId") == "" or event.get("subEventName") == "":
            empty_subtype_by_name[event_name] += 1
        if event.get("playerId") == 0:
            player_zero_by_name[event_name] += 1
            if event_name == "Duel":
                player_zero_duel_subtype[event.get("subEventName")] += 1

        if isinstance(positions, list):
            position_lengths[len(positions)] += 1
            if len(positions) == 1:
                single_position_by_name[event_name] += 1
            for point in positions:
                if not isinstance(point, dict):
                    missing_coord += 1
                    continue
                position_key_sets[tuple(sorted(point.keys()))] += 1
                x_value = point.get("x")
                y_value = point.get("y")
                if "x" not in point or "y" not in point:
                    missing_coord += 1
                    continue
                if not _in_unit_interval(x_value) or not _in_unit_interval(y_value):
                    if not isinstance(x_value, (int, float)) or not isinstance(y_value, (int, float)):
                        non_numeric_coord += 1
                    else:
                        outside_coord += 1
        else:
            position_lengths["not_list"] += 1

        event_sec = event.get("eventSec")
        if not isinstance(event_sec, (int, float)) or isinstance(event_sec, bool):
            bad_event_sec["not_numeric"] += 1
        elif event_sec < 0:
            bad_event_sec["negative"] += 1
        elif event_sec > 3600:
            bad_event_sec["over_60_minutes"] += 1

        match_id = event.get("matchId")
        player_id = event.get("playerId")
        team_id = event.get("teamId")
        events_per_match[match_id] += 1
        if match_id not in context["match_ids"]:
            match_not_in_england[match_id] += 1
        else:
            if team_id not in context["teams_by_match"].get(match_id, set()):
                team_not_in_match += 1
            if player_id not in context["squad_by_match"].get(match_id, set()):
                player_not_in_squad += 1
        if player_id not in players:
            player_not_in_file[player_id] += 1
            if player_id is None:
                player_missing += 1
        if team_id not in teams:
            team_not_in_file += 1

        tag_set = set(tag_ids)
        is_pass = event_name == "Pass"
        is_shot = event_name == "Shot"
        is_duel = event_name == "Duel"
        if is_pass:
            metric["pass"] += 1
            has_accurate = accurate_id in tag_set
            has_inaccurate = inaccurate_id in tag_set
            if has_accurate and has_inaccurate:
                both_accuracy += 1
            elif has_accurate:
                metric["accurate_pass"] += 1
            elif has_inaccurate:
                metric["not_accurate_pass"] += 1
            else:
                neither_accuracy_on_pass += 1
        if is_shot:
            metric["shot"] += 1
            if goal_id in tag_set:
                metric["shot_with_goal_tag"] += 1
        if is_duel:
            metric["duel"] += 1
        if key_pass_id in tag_set:
            metric["key_pass_tag"] += 1
            if is_pass:
                metric["key_pass_tag_on_pass"] += 1
        if assist_id in tag_set:
            metric["assist_tag"] += 1
            if is_pass:
                metric["assist_tag_on_pass"] += 1
        if goal_id in tag_set:
            metric["goal_tag"] += 1
            goal_tag_by_name[event_name] += 1
        if own_goal_id in tag_set:
            own_goal_tag_by_name[event_name] += 1
        if assist_id in tag_set:
            assist_tag_by_name[event_name] += 1
        if key_pass_id in tag_set:
            key_pass_tag_by_name[event_name] += 1

        if isinstance(period, str) and isinstance(event_sec, (int, float)) and not isinstance(event_sec, bool):
            periods_seen.add((match_id, period))
            current = half_max.get((match_id, period))
            if current is None or event_sec > current:
                half_max[(match_id, period)] = event_sec
            if sub_name == "Whistle":
                whistle_max[(match_id, period)] = event_sec

        for label, bucket in card_tag_events.items():
            if single_tag[label] in tag_set:
                bucket.append((match_id, player_id, period, event_sec))

        if event_name in EVENT_LABELS:
            focus_pair_counts[event_name] += 1

    england_ids = context["match_ids"]
    matches_with_events = {match_id for match_id in events_per_match if match_id in england_ids}
    per_match_counts = [events_per_match[match_id] for match_id in matches_with_events]

    def half_summary(period: str) -> dict:
        maxima = [value for (match_id, seen_period), value in half_max.items() if seen_period == period]
        whistles = [value for (match_id, seen_period), value in whistle_max.items() if seen_period == period]
        return {
            "match_periods": len(maxima),
            "max_event_sec_min": min(maxima) if maxima else None,
            "max_event_sec_median": _median(maxima),
            "max_event_sec_max": max(maxima) if maxima else None,
            "max_event_sec_over_45_min": sum(1 for value in maxima if value > 45 * 60),
            "max_event_sec_over_50_min": sum(1 for value in maxima if value > 50 * 60),
            "periods_with_whistle_subevent": len(whistles),
            "whistle_event_sec_median": _median(whistles),
        }

    def stored_without_tag(label: str, stored_key: str) -> int:
        tagged = {(match_id, player_id) for match_id, player_id, _period, _sec in card_tag_events[label]}
        missing = 0
        for (match_id, player_id), stored in context["stored_cards"].items():
            if stored.get(stored_key) in (None, 0):
                continue
            if (match_id, player_id) not in tagged:
                missing += 1
        return missing

    def card_agreement(label: str, stored_key: str, include_gap: bool = True) -> dict:
        compared = 0
        missing_stored = 0
        diffs = []
        for match_id, player_id, period, event_sec in card_tag_events[label]:
            stored = context["stored_cards"].get((match_id, player_id))
            if stored is None or stored.get(stored_key) in (None, 0):
                missing_stored += 1
                continue
            clock = _clock_minute(period, event_sec)
            if clock is None:
                continue
            compared += 1
            diffs.append(abs(clock - stored[stored_key]))
        close = sum(1 for value in diffs if value <= 1.0)
        return {
            "tag_events": len(card_tag_events[label]),
            "tag_events_without_nonzero_stored_card": missing_stored,
            "compared_with_stored_minute": compared,
            "within_1_minute": close,
            "abs_diff_median_minutes": _median(diffs),
            "stored_nonzero_rows_without_this_tag": (
                stored_without_tag(label, stored_key) if include_gap else None
            ),
        }

    return {
        "records": len(events),
        "keys": sorted(keys_union),
        "missing_required_key": dict(missing_key),
        "field_types": {key: dict(counts) for key, counts in sorted(type_counts.items())},
        "duplicate_event_ids": duplicate_ids,
        "null_event_ids": null_ids,
        "unique_event_ids": len(seen_ids),
        "event_name_counts": dict(event_names),
        "match_period_counts": {str(key): value for key, value in periods.items()},
        "empty_subtype_by_event_name": dict(empty_subtype_by_name),
        "player_id_zero_by_event_name": dict(player_zero_by_name),
        "player_id_zero_duel_subtypes": dict(player_zero_duel_subtype),
        "own_goal_tag_by_event_name": dict(own_goal_tag_by_name),
        "single_position_by_event_name": dict(single_position_by_name),
        "goal_tag_by_event_name": dict(goal_tag_by_name),
        "assist_tag_by_event_name": dict(assist_tag_by_name),
        "key_pass_tag_by_event_name": dict(key_pass_tag_by_name),
        "event_pair_not_in_name_map": pair_not_in_map,
        "event_name_disagrees_with_name_map": name_disagrees_with_map,
        "mapped_event_ids_for_labels": {label: sorted(ids) for label, ids in label_to_event_ids.items()},
        "resolved_tag_ids": single_tag,
        "focus_event_counts": dict(focus_pair_counts),
        "focus_subevent_counts": {
            f"{event_name} | {sub_name}": count
            for (event_name, sub_name), count in sorted(subevent_for_focus.items())
        },
        "tag_key_sets": {str(key): value for key, value in tag_key_sets.items()},
        "unknown_tag_ids": {str(key): value for key, value in unknown_tag_ids.items()},
        "position_list_lengths": {str(key): value for key, value in position_lengths.items()},
        "position_key_sets": {str(key): value for key, value in position_key_sets.items()},
        "coordinates_outside_0_to_100": outside_coord,
        "coordinates_non_numeric": non_numeric_coord,
        "coordinates_missing_xy": missing_coord,
        "event_sec_problems": dict(bad_event_sec),
        "passes_with_both_accuracy_tags": both_accuracy,
        "passes_with_neither_accuracy_tag": neither_accuracy_on_pass,
        "metrics_from_published_labels": dict(metric),
        "links": {
            "england_matches": len(england_ids),
            "england_matches_with_events": len(matches_with_events),
            "england_matches_without_events": sorted(england_ids - matches_with_events),
            "event_match_ids_not_in_england_file": {
                str(key): value for key, value in match_not_in_england.items()
            },
            "events_per_england_match_min": min(per_match_counts) if per_match_counts else None,
            "events_per_england_match_median": _median([float(value) for value in per_match_counts]),
            "events_per_england_match_max": max(per_match_counts) if per_match_counts else None,
            "player_id_not_in_players_file": {
                str(key): value for key, value in player_not_in_file.items()
            },
            "team_id_not_in_teams_file": team_not_in_file,
            "team_id_not_in_that_match": team_not_in_match,
            "player_id_not_in_that_match_squad": player_not_in_squad,
        },
        "half_length_from_event_sec": {
            "1H": half_summary("1H"),
            "2H": half_summary("2H"),
            "other_periods": sorted({period for _match, period in periods_seen if period not in {"1H", "2H"}}),
        },
        "card_tag_vs_lineup_field": {
            "stored_red_coverage": {
                "stored_nonzero_rows": len(
                    {
                        pair
                        for pair, stored in context["stored_cards"].items()
                        if stored.get("red") not in (None, 0)
                    }
                ),
                "stored_with_red_tag": len(
                    {
                        (match_id, player_id)
                        for match_id, player_id, _period, _sec in card_tag_events["red_card"]
                    }
                    & {
                        pair
                        for pair, stored in context["stored_cards"].items()
                        if stored.get("red") not in (None, 0)
                    }
                ),
                "stored_with_second_yellow_tag_and_not_red_tag": len(
                    (
                        {
                            (match_id, player_id)
                            for match_id, player_id, _period, _sec in card_tag_events["second_yellow_card"]
                        }
                        - {
                            (match_id, player_id)
                            for match_id, player_id, _period, _sec in card_tag_events["red_card"]
                        }
                    )
                    & {
                        pair
                        for pair, stored in context["stored_cards"].items()
                        if stored.get("red") not in (None, 0)
                    }
                ),
                "stored_with_neither_tag": len(
                    {
                        pair
                        for pair, stored in context["stored_cards"].items()
                        if stored.get("red") not in (None, 0)
                    }
                    - {
                        (match_id, player_id)
                        for match_id, player_id, _period, _sec in card_tag_events["red_card"]
                    }
                    - {
                        (match_id, player_id)
                        for match_id, player_id, _period, _sec in card_tag_events["second_yellow_card"]
                    }
                ),
            },
            "red_card": card_agreement("red_card", "red"),
            "yellow_card": card_agreement("yellow_card", "yellow"),
            "second_yellow_card_vs_stored_red": card_agreement(
                "second_yellow_card", "red", include_gap=False
            ),
            "clock_rule": (
                "Compared tag eventSec with the lineup card field using "
                "1H: eventSec/60 and 2H: 45 + eventSec/60. "
                "Agreement within 1 minute supports reading the lineup field as a minute. "
                "It is not a player-minutes calculation."
            ),
        },
    }


def cohort_event_check(events: list, groups: dict[str, set], tag_map: dict[int, str]) -> dict:
    accurate_id = ids_for_label(tag_map, "accurate")[0]
    assist_id = ids_for_label(tag_map, "assist")[0]
    key_pass_id = ids_for_label(tag_map, "keyPass")[0]
    totals = {name: Counter() for name in ("all", "bench_only", "on_pitch_from_squad_lists")}
    players_with_events = {name: set() for name in totals}
    for event in events:
        player_id = event.get("playerId")
        if player_id not in groups["all"]:
            continue
        tags = event.get("tags") if isinstance(event.get("tags"), list) else []
        tag_ids = {tag.get("id") for tag in tags if isinstance(tag, dict)}
        event_name = event.get("eventName")
        buckets = ["all"]
        if player_id in groups["bench_only"]:
            buckets.append("bench_only")
        if player_id in groups["on_pitch_from_squad_lists"]:
            buckets.append("on_pitch_from_squad_lists")
        for bucket in buckets:
            players_with_events[bucket].add(player_id)
            totals[bucket]["events"] += 1
            if event_name == "Shot":
                totals[bucket]["shots"] += 1
            if event_name == "Pass":
                totals[bucket]["passes"] += 1
                if accurate_id in tag_ids:
                    totals[bucket]["accurate_passes"] += 1
            if event_name == "Duel":
                totals[bucket]["duels"] += 1
            if key_pass_id in tag_ids:
                totals[bucket]["key_pass_tags"] += 1
            if assist_id in tag_ids:
                totals[bucket]["assist_tags"] += 1
    summary = {}
    for name, ids in groups.items():
        summary[name] = {
            "players": len(ids),
            "players_with_at_least_one_event": len(players_with_events[name]),
            "players_with_no_events": len(ids - players_with_events[name]),
            "event_totals": dict(totals[name]),
        }
    return summary


def build_report() -> dict:
    if not EVENTS_ZIP.is_file():
        raise FileNotFoundError(EVENTS_ZIP)
    zip_size = EVENTS_ZIP.stat().st_size
    zip_md5 = meta.md5_file(EVENTS_ZIP)
    zip_sha = meta.sha256_file(EVENTS_ZIP)
    members = zip_member_listing(EVENTS_ZIP)
    if not ENGLAND_EVENTS_PATH.is_file():
        raise FileNotFoundError(
            f"{ENGLAND_EVENTS_PATH} is missing. Extract only {ENGLAND_EVENTS_NAME} from the zip."
        )
    extracted_size = ENGLAND_EVENTS_PATH.stat().st_size
    extracted_sha = meta.sha256_file(ENGLAND_EVENTS_PATH)
    listed = next(item for item in members if item["name"] == ENGLAND_EVENTS_NAME)

    events = json.loads(ENGLAND_EVENTS_PATH.read_text(encoding="utf-8"))
    if not isinstance(events, list):
        raise RuntimeError(f"England events JSON root is {type(events).__name__}, expected a list.")

    event_map = load_event_name_map(RAW_DIR / "eventid2name.csv")
    tag_map = load_tag_name_map(RAW_DIR / "tags2name.csv")
    players = meta.load_json(RAW_DIR / "players.json")
    teams = meta.load_json(RAW_DIR / "teams.json")
    matches_by_file, _member_hashes = meta.load_matches_zip(RAW_DIR / "matches.zip")
    england_matches = matches_by_file[meta.ENGLAND_MEMBER]
    players_by_id, _dupes = meta.index_by_wyid(players)
    context = england_match_context(england_matches)
    appearances = meta.appearance_sets(england_matches)
    groups = reference_young_forward_ids(players_by_id, appearances)
    quality = audit_events(
        events,
        context,
        set(players_by_id),
        set(meta.index_by_wyid(teams)[0]),
        event_map,
        tag_map,
    )
    cohort = cohort_event_check(events, groups, tag_map)
    return {
        "audit": "phase_1b_england_events",
        "integrity": {
            "events_zip_bytes": zip_size,
            "events_zip_bytes_match_figshare": zip_size == EXPECTED_ZIP_BYTES,
            "events_zip_md5": zip_md5,
            "events_zip_md5_match_figshare": zip_md5 == EXPECTED_ZIP_MD5,
            "events_zip_sha256": zip_sha,
            "zip_members": members,
            "england_member": ENGLAND_EVENTS_NAME,
            "england_member_uncompressed_bytes": listed["uncompressed_bytes"],
            "extracted_bytes": extracted_size,
            "extracted_bytes_match_zip_member": extracted_size == listed["uncompressed_bytes"],
            "extracted_sha256": extracted_sha,
        },
        "quality": quality,
        "young_forward_cohort": cohort,
        "metric_rules": {
            "shot": "eventName equal to event_label Shot in eventid2name.csv",
            "pass": "eventName equal to event_label Pass",
            "accurate_pass": "Pass plus the tag whose Label is accurate",
            "not_accurate_pass": "Pass plus the tag whose Label is not accurate",
            "key_pass": "any event carrying the tag whose Label is keyPass; also counted when the event is a Pass",
            "assist": "any event carrying the tag whose Label is assist; the tag map names the tag and does not define the Wyscout assist rule",
            "duel": "eventName equal to event_label Duel; subtypes are the published subevent labels",
            "not_calculated": ["expected goals", "market value", "minutes per 90", "exact minutes played"],
        },
    }


def main() -> None:
    report = build_report()
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"\nWrote {SUMMARY_PATH}")


if __name__ == "__main__":
    main()
