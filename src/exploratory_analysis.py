"""Phase 3A exploratory description of the provisional young-forward cohort.

The script reads the England raw files, rebuilds the Phase 2B and Phase 2C
tables, and writes figures. It does not reclassify participation. The seven
unused-substitute rows that carry events stay quarantined.

Ratios with a zero denominator stay missing. No per-90 rate, ranking, or
weight is calculated.

Run from the repository root:

    py -3 src/exploratory_analysis.py
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import audit_england_events as events_audit
import build_player_features as features
import build_player_participation as participation

REPO_ROOT = Path(__file__).resolve().parents[1]
VISUALS = REPO_ROOT / "visuals"
PROCESSED = REPO_ROOT / "data" / "processed"
SUMMARY_PATH = PROCESSED / "phase3a_exploratory_summary.json"

EXPLORATORY_THRESHOLDS = (0, 1, 5, 15)
EXPOSURE_BAND_MIN = 28
RANGE_MIN_APPEARANCES = 8
WINDOW_SECONDS = 30.0

FIGURES = (
    "cohort_participation.png",
    "appearance_distribution.png",
    "shots_against_appearances.png",
    "passes_against_accuracy.png",
    "duel_composition.png",
    "shot_origins.png",
    "pass_starts.png",
    "exposure_band_counts.png",
    "pass_accuracy_match_range.png",
)

SOURCE_LINE = (
    "Source: Pappalardo et al. (2019), Scientific Data 6:236, CC BY 4.0. "
    "Wyscout events, English first division 2017/18."
)


def median(values: list[float]):
    if not values:
        return None
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def nearest_rank(values: list[float], percent: float):
    """Nearest-rank percentile. percent is between 0 and 100."""
    if not values:
        return None
    ordered = sorted(values)
    rank = max(1, int(round(percent / 100 * len(ordered))))
    return ordered[min(rank, len(ordered)) - 1]


def _ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda index: values[index])
    ranks = [0.0] * len(values)
    cursor = 0
    while cursor < len(values):
        end = cursor
        while end + 1 < len(values) and values[order[end + 1]] == values[order[cursor]]:
            end += 1
        average = (cursor + 1 + end + 1) / 2
        for index in range(cursor, end + 1):
            ranks[order[index]] = average
        cursor = end + 1
    return ranks


def spearman(left: list[float], right: list[float]):
    """Descriptive rank correlation. None when either series does not vary."""
    if len(left) != len(right) or len(left) < 3:
        return None
    left_ranks = _ranks(left)
    right_ranks = _ranks(right)
    left_mean = sum(left_ranks) / len(left_ranks)
    right_mean = sum(right_ranks) / len(right_ranks)
    numerator = sum((a - left_mean) * (b - right_mean) for a, b in zip(left_ranks, right_ranks))
    left_scale = sum((a - left_mean) ** 2 for a in left_ranks) ** 0.5
    right_scale = sum((b - right_mean) ** 2 for b in right_ranks) ** 0.5
    if left_scale == 0 or right_scale == 0:
        return None
    return numerator / (left_scale * right_scale)


def display_text(text: str) -> str:
    """Decode literal backslash-u sequences stored in players.json. The raw file is not edited."""
    return re.sub(r"\\u([0-9a-fA-F]{4})", lambda match: chr(int(match.group(1), 16)), text)


def player_label(person: dict | None, player_id: int) -> str:
    if not person:
        return f"player {player_id}"
    short = person.get("shortName") or ""
    if short:
        return display_text(short)
    last = person.get("lastName") or f"player {player_id}"
    return display_text(last)


def _cohort_season(season_rows: list[dict]) -> list[dict]:
    return [row for row in season_rows if row["in_provisional_young_forward_cohort"]]


def _on_pitch_cohort_matches(match_rows: list[dict]) -> list[dict]:
    return [
        row
        for row in match_rows
        if row["in_provisional_young_forward_cohort"] and row["exposure_class"] == "confirmed_on_pitch"
    ]


def sensitivity_table(season_rows: list[dict]) -> list[dict]:
    cohort = _cohort_season(season_rows)
    rows = []
    for threshold in EXPLORATORY_THRESHOLDS:
        kept = [row for row in cohort if row["confirmed_on_pitch_appearances"] >= threshold]
        with_passes = [row for row in kept if row["pass_attempts"] > 0]
        with_appearances = [row for row in kept if row["confirmed_on_pitch_appearances"] > 0]
        per_appearance = [
            row["shot_count"] / row["confirmed_on_pitch_appearances"] for row in with_appearances
        ]
        rows.append(
            {
                "minimum_confirmed_appearances": threshold,
                "label": "exploratory sensitivity, not a valid sample-size rule",
                "players_included": len(kept),
                "players_excluded": len(cohort) - len(kept),
                "coverage_of_39": len(kept) / len(cohort) if cohort else None,
                "players_with_defined_pass_accuracy": len(with_passes),
                "players_with_undefined_pass_accuracy": len(kept) - len(with_passes),
                "median_confirmed_appearances": median([row["confirmed_on_pitch_appearances"] for row in kept]),
                "median_shots": median([row["shot_count"] for row in kept]),
                "median_pass_attempts": median([row["pass_attempts"] for row in kept]),
                "median_pass_accuracy": median([row["pass_accuracy"] for row in with_passes]),
                "median_shots_per_confirmed_appearance": median(per_appearance),
                "total_on_pitch_events": sum(row["event_count"] for row in kept),
                "total_shots": sum(row["shot_count"] for row in kept),
                "total_passes": sum(row["pass_attempts"] for row in kept),
            }
        )
    return rows


def _points(rows: list[dict], field: str) -> list[list[float]]:
    points = []
    for row in rows:
        points.extend(row[field])
    return points


def build_analysis(match_rows: list[dict], season_rows: list[dict], players_by_id: dict) -> dict:
    cohort = _cohort_season(season_rows)
    on_pitch = _on_pitch_cohort_matches(match_rows)
    cohort_matches = [row for row in match_rows if row["in_provisional_young_forward_cohort"]]
    played = [row for row in cohort if row["confirmed_on_pitch_appearances"] > 0]
    no_exposure = [row for row in cohort if row["no_on_pitch_exposure"]]
    with_passes = [row for row in played if row["pass_attempts"] > 0]
    with_duels = [row for row in played if row["duel_count"] > 0]
    shot_points = _points(on_pitch, "_shot_origins")
    pass_points = _points(on_pitch, "_pass_starts")
    all_shot_points = _points(match_rows, "_shot_origins")
    shot_x = [point[0] for point in shot_points]
    all_shot_x = [point[0] for point in all_shot_points]

    by_player_matches: dict[int, list[dict]] = defaultdict(list)
    for row in on_pitch:
        by_player_matches[row["player_id"]].append(row)
    ranges = []
    for player_id, rows in by_player_matches.items():
        counts = [item["event_count"] for item in rows]
        pass_rows = [item for item in rows if item["pass_attempts"] > 0]
        season = next(item for item in cohort if item["player_id"] == player_id)
        ranges.append(
            {
                "player_id": player_id,
                "label": player_label(players_by_id.get(player_id), player_id),
                "confirmed_appearances": len(rows),
                "event_count_min": min(counts),
                "event_count_max": max(counts),
                "event_count_range": max(counts) - min(counts),
                "match_pass_rows": pass_rows,
                "season_pass_accuracy": season["pass_accuracy"],
                "season_pass_attempts": season["pass_attempts"],
            }
        )

    band = [
        row for row in played if row["confirmed_on_pitch_appearances"] >= EXPOSURE_BAND_MIN
    ]
    band.sort(key=lambda row: (row["confirmed_on_pitch_appearances"], row["player_id"]))
    accuracy_range = [
        row
        for row in ranges
        if row["confirmed_appearances"] >= RANGE_MIN_APPEARANCES and len(row["match_pass_rows"]) >= 2
    ]
    accuracy_range.sort(key=lambda row: (row["confirmed_appearances"], row["player_id"]))

    return {
        "cohort_players": len(cohort),
        "players_with_confirmed_appearance": len(played),
        "players_without_confirmed_appearance": len(no_exposure),
        "cohort_match_rows": len(cohort_matches),
        "cohort_match_exposure": dict(Counter(row["exposure_class"] for row in cohort_matches)),
        "unknown_participation_rows": sum(row["unknown_participation_rows"] for row in cohort),
        "players_with_an_unknown_row": sum(row["unknown_participation_rows"] > 0 for row in cohort),
        "zero_event_confirmed_appearances": sum(row["zero_event_confirmed_appearances"] for row in cohort),
        "on_pitch_events": sum(row["event_count"] for row in cohort),
        "on_pitch_shots": sum(row["shot_count"] for row in cohort),
        "on_pitch_passes": sum(row["pass_attempts"] for row in cohort),
        "on_pitch_accurate_passes": sum(row["accurate_passes"] for row in cohort),
        "on_pitch_duels": sum(row["duel_count"] for row in cohort),
        "duel_subtypes": {
            "Air duel": sum(row["duel_air"] for row in cohort),
            "Ground attacking duel": sum(row["duel_ground_attacking"] for row in cohort),
            "Ground defending duel": sum(row["duel_ground_defending"] for row in cohort),
            "Ground loose ball duel": sum(row["duel_ground_loose"] for row in cohort),
        },
        "appearance_counts": sorted(row["confirmed_on_pitch_appearances"] for row in cohort),
        "players_with_more_than_one_team": sum(row["team_count"] > 1 for row in cohort),
        "event_count_median_among_30": median([row["event_count"] for row in played]),
        "event_count_iqr_among_30": [
            nearest_rank([row["event_count"] for row in played], 25),
            nearest_rank([row["event_count"] for row in played], 75),
        ],
        "shot_count_median_among_30": median([row["shot_count"] for row in played]),
        "pass_accuracy_median_where_defined": median([row["pass_accuracy"] for row in with_passes]),
        "players_with_defined_pass_accuracy": len(with_passes),
        "players_with_undefined_pass_accuracy": len(cohort) - len(with_passes),
        "players_with_no_on_pitch_pass": [
            {
                "player_id": row["player_id"],
                "label": player_label(players_by_id.get(row["player_id"]), row["player_id"]),
                "appearances": row["confirmed_on_pitch_appearances"],
                "no_on_pitch_exposure": row["no_on_pitch_exposure"],
            }
            for row in cohort
            if row["pass_attempts"] == 0
        ],
        "spearman_appearances_vs_shots": spearman(
            [row["confirmed_on_pitch_appearances"] for row in played],
            [row["shot_count"] for row in played],
        ),
        "spearman_appearances_vs_events": spearman(
            [row["confirmed_on_pitch_appearances"] for row in played],
            [row["event_count"] for row in played],
        ),
        "spearman_passes_vs_accuracy": spearman(
            [row["pass_attempts"] for row in with_passes],
            [row["pass_accuracy"] for row in with_passes],
        ),
        "within_player_event_range_median": median([row["event_count_range"] for row in ranges]),
        "shot_origin_count_on_pitch_cohort": len(shot_points),
        "shot_origin_x_median_cohort": median(shot_x),
        "shot_origin_x_median_all_player_rows": median(all_shot_x),
        "shot_origins_with_x_at_least_50": sum(point[0] >= 50 for point in shot_points),
        "pass_start_count_on_pitch_cohort": len(pass_points),
        "pass_start_x_median_cohort": median([point[0] for point in pass_points]),
        "orientation_supports_attacking_x100": bool(all_shot_x) and median(all_shot_x) > 50,
        "sensitivity": sensitivity_table(season_rows),
        "played_for_plots": [
            {
                "player_id": row["player_id"],
                "label": player_label(players_by_id.get(row["player_id"]), row["player_id"]),
                "appearances": row["confirmed_on_pitch_appearances"],
                "events": row["event_count"],
                "shots": row["shot_count"],
                "passes": row["pass_attempts"],
                "pass_accuracy": row["pass_accuracy"],
                "duels": row["duel_count"],
                "duel_air": row["duel_air"],
                "duel_ground_attacking": row["duel_ground_attacking"],
                "duel_ground_defending": row["duel_ground_defending"],
                "duel_ground_loose": row["duel_ground_loose"],
            }
            for row in sorted(played, key=lambda item: (item["confirmed_on_pitch_appearances"], item["player_id"]))
        ],
        "shot_origins": shot_points,
        "pass_starts": pass_points,
        "exposure_band": [
            {
                "player_id": row["player_id"],
                "label": player_label(players_by_id.get(row["player_id"]), row["player_id"]),
                "appearances": row["confirmed_on_pitch_appearances"],
                "shots": row["shot_count"],
                "passes": row["pass_attempts"],
                "accurate_passes": row["accurate_passes"],
                "pass_accuracy": row["pass_accuracy"],
                "duels": row["duel_count"],
                "events": row["event_count"],
            }
            for row in band
        ],
        "accuracy_ranges": [
            {
                "player_id": row["player_id"],
                "label": row["label"],
                "confirmed_appearances": row["confirmed_appearances"],
                "season_pass_accuracy": row["season_pass_accuracy"],
                "season_pass_attempts": row["season_pass_attempts"],
                "match_min": min(item["pass_accuracy"] for item in row["match_pass_rows"]),
                "match_max": max(item["pass_accuracy"] for item in row["match_pass_rows"]),
                "match_min_passes": min(row["match_pass_rows"], key=lambda item: item["pass_accuracy"])["pass_attempts"],
                "match_max_passes": max(row["match_pass_rows"], key=lambda item: item["pass_accuracy"])["pass_attempts"],
                "matches_with_a_pass": len(row["match_pass_rows"]),
            }
            for row in accuracy_range
        ],
    }


def investigate_conflicts(matches, players_by_id, events, participation_rows, teams_by_id) -> list[dict]:
    """Describe unused-substitute rows that still have events. Do not relabel them."""
    unused = [
        row
        for row in participation_rows
        if row["participation_status"] == "unused_substitute" and row["event_count"] > 0
    ]
    keys = {(row["match_id"], row["team_id"], row["player_id"]) for row in unused}
    team_keys = {(match_id, team_id) for match_id, team_id, _player_id in keys}
    by_match = {match.get("wyId"): match for match in matches}
    grouped = defaultdict(list)
    by_team = defaultdict(list)
    for event in events:
        team_key = (event.get("matchId"), event.get("teamId"))
        if team_key not in team_keys:
            continue
        grouped[(team_key[0], team_key[1], event.get("playerId"))].append(event)
        by_team[team_key].append(event)

    reports = []
    for row in sorted(unused, key=lambda item: (item["match_id"], item["team_id"], item["player_id"])):
        key = (row["match_id"], row["team_id"], row["player_id"])
        match = by_match[row["match_id"]]
        block = next(item for item in participation.meta.team_blocks(match) if item.get("teamId") == row["team_id"])
        other = next(item for item in participation.meta.team_blocks(match) if item.get("teamId") != row["team_id"])
        formation = block.get("formation") or {}
        lineup = [item.get("playerId") for item in (formation.get("lineup") or [])]
        bench = [item.get("playerId") for item in (formation.get("bench") or [])]
        substitutions = formation.get("substitutions") if isinstance(formation.get("substitutions"), list) else []
        own = sorted(grouped[key], key=lambda item: (str(item.get("matchPeriod")), item.get("eventSec") or 0))
        start = min(item.get("eventSec") or 0 for item in own)
        end = max(item.get("eventSec") or 0 for item in own)
        window_players = {
            item.get("playerId")
            for item in by_team[(row["match_id"], row["team_id"])]
            if item.get("matchPeriod") == "2H"
            and item.get("playerId") not in (None, 0)
            and start - WINDOW_SECONDS <= (item.get("eventSec") or 0) <= end + WINDOW_SECONDS
        }
        recorded = []
        for sub in substitutions:
            incoming = sub.get("playerIn")
            incoming_events = grouped.get((row["match_id"], row["team_id"], incoming), [])
            recorded.append(
                {
                    "player_id": incoming,
                    "label": player_label(players_by_id.get(incoming), incoming),
                    "minute": sub.get("minute"),
                    "player_out": sub.get("playerOut"),
                    "event_count": len(incoming_events),
                    "on_bench": incoming in bench,
                }
            )
        names = Counter(item.get("eventName") for item in own)
        pattern = _conflict_pattern(own)
        person = players_by_id.get(row["player_id"]) or {}
        role = (person.get("role") or {}).get("name")
        reports.append(
            {
                "match_id": row["match_id"],
                "team_id": row["team_id"],
                "player_id": row["player_id"],
                "player_label": player_label(person, row["player_id"]),
                "role": role,
                "birth_date": person.get("birthDate"),
                "team_name": (teams_by_id.get(row["team_id"]) or {}).get("name"),
                "opponent_name": (teams_by_id.get(other.get("teamId")) or {}).get("name"),
                "match_label": match.get("label"),
                "match_date_utc": match.get("dateutc"),
                "participation_status": row["participation_status"],
                "in_lineup": row["player_id"] in lineup,
                "on_bench": row["player_id"] in bench,
                "named_as_player_in": any(sub.get("playerIn") == row["player_id"] for sub in substitutions),
                "substitution_count": len(substitutions),
                "substitutions": substitutions,
                "event_count": len(own),
                "event_names": dict(names),
                "periods": dict(Counter(item.get("matchPeriod") for item in own)),
                "event_sec_min": start,
                "event_sec_max": end,
                "distinct_players_in_second_half_window": len(window_players),
                "recorded_player_in": recorded,
                "every_recorded_player_in_has_an_event": all(item["event_count"] > 0 for item in recorded) if recorded else False,
                "pattern": pattern,
                "possible_explanations": _explanations(pattern, recorded),
                "recommended_treatment": "retain_and_quarantine",
                "reclassified": False,
                "in_provisional_young_forward_cohort": row["in_provisional_young_forward_cohort"],
            }
        )
    return reports


def _conflict_pattern(events: list[dict]) -> str:
    if len(events) == 1 and events[0].get("eventName") == "Foul" and events[0].get("subEventName") == "Out of game foul":
        return "single_out_of_game_foul"
    if len(events) == 1:
        return "single_other_event"
    if all(item.get("matchPeriod") == "2H" for item in events) and len(events) >= 10:
        return "sustained_second_half_sequence"
    return "short_sequence"


def _explanations(pattern: str, recorded: list[dict]) -> list[str]:
    shared = (
        "The squad metadata put this player on the bench, not in the lineup, and not in playerIn. "
        "The event file attributes events to the same match, team, and player id."
    )
    if pattern == "single_out_of_game_foul":
        return [
            shared,
            "One out-of-game foul is compatible with a bench incident, and it is also compatible with a wrong player id. The file does not decide which.",
        ]
    if pattern == "single_other_event":
        return [
            shared,
            "A single event, without a recorded substitution, is too little to treat the player as on the pitch.",
        ]
    recorded_note = (
        "Every recorded playerIn in this team-match also has at least one event."
        if recorded and all(item["event_count"] > 0 for item in recorded)
        else "At least one recorded playerIn has no event."
    )
    return [
        shared,
        "The events form a second-half sequence, which would fit an unrecorded or mis-named substitution.",
        recorded_note + " That blocks a simple claim that the substitution list used the wrong incoming id and the event id is the right one.",
        "The alternative, that the event player id is wrong, is also not proved. No external match report is used to break the tie.",
    ]


def _footer(fig, caption: str, right: float = 1) -> None:
    fig.text(0.01, 0.01, caption + "\n" + SOURCE_LINE, ha="left", va="bottom", fontsize=7.5, color="#333333", wrap=True)
    fig.tight_layout(rect=(0, 0.12, right, 1))


def _style(ax) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#e5e7eb", zorder=0)
    ax.set_axisbelow(True)


def write_figures(analysis: dict, directory: Path) -> list[Path]:
    directory.mkdir(parents=True, exist_ok=True)
    paths = [
        _cohort_figure(analysis, directory / FIGURES[0]),
        _appearance_figure(analysis, directory / FIGURES[1]),
        _shots_figure(analysis, directory / FIGURES[2]),
        _passes_figure(analysis, directory / FIGURES[3]),
        _duel_figure(analysis, directory / FIGURES[4]),
        _shot_map(analysis, directory / FIGURES[5]),
        _pass_map(analysis, directory / FIGURES[6]),
        _band_figure(analysis, directory / FIGURES[7]),
        _range_figure(analysis, directory / FIGURES[8]),
    ]
    plt.close("all")
    return paths


def _cohort_figure(analysis: dict, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    labels = ["No confirmed\non-pitch appearance", "At least one confirmed\non-pitch appearance"]
    values = [analysis["players_without_confirmed_appearance"], analysis["players_with_confirmed_appearance"]]
    ax.bar(labels, values, color=["#9ca3af", "#1f4e79"], zorder=2)
    for index, value in enumerate(values):
        ax.text(index, value + 0.4, str(value), ha="center", va="bottom")
    ax.set_ylim(0, max(values) + 6)
    ax.set_ylabel("Players in the provisional cohort")
    ax.set_title("Provisional young forwards by confirmed participation")
    _style(ax)
    _footer(
        fig,
        "Thirty-nine players meet the provisional age and Forward rule. "
        "Nine have no confirmed on-pitch row. A blank performance ratio for those nine is undefined, not a score of zero. "
        "Two of the thirty also have one unknown bench row.",
    )
    fig.savefig(path, dpi=140)
    return path


def _appearance_figure(analysis: dict, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    counts = analysis["appearance_counts"]
    bins = range(0, max(counts) + 2)
    ax.hist(counts, bins=bins, color="#1f4e79", edgecolor="white", zorder=2)
    ax.set_xlabel("Confirmed on-pitch appearances in the season")
    ax.set_ylabel("Players")
    ax.set_title("Confirmed appearances among the 39 provisional forwards")
    _style(ax)
    _footer(
        fig,
        "Each bar counts players. A confirmed appearance is a started match or a recorded substitute-on, including two cohort appearances with zero events. "
        "The nine zeros are unused-only players. This is not a minutes distribution.",
    )
    fig.savefig(path, dpi=140)
    return path


def _shots_figure(analysis: dict, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    rows = analysis["played_for_plots"]
    ax.scatter(
        [row["appearances"] for row in rows],
        [row["shots"] for row in rows],
        s=36,
        color="#1f4e79",
        zorder=2,
    )
    ax.set_xlabel("Confirmed on-pitch appearances")
    ax.set_ylabel("Shot events during those appearances")
    ax.set_title("Shot events and confirmed appearances")
    _style(ax)
    _footer(
        fig,
        f"One point is one of the {len(rows)} players with a confirmed appearance. "
        "The vertical axis is a count of Shot events, not goals and not expected goals. "
        "Players with no confirmed appearance are omitted here and remain in the cohort count.",
    )
    fig.savefig(path, dpi=140)
    return path


def _passes_figure(analysis: dict, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    rows = [row for row in analysis["played_for_plots"] if row["passes"] > 0]
    ax.scatter(
        [row["passes"] for row in rows],
        [row["pass_accuracy"] for row in rows],
        s=36,
        color="#e07a3d",
        zorder=2,
    )
    ax.set_xlabel("Pass attempts (denominator of the ratio)")
    ax.set_ylabel("Accurate-tag passes / pass attempts")
    ax.set_ylim(0, 1)
    ax.set_title("Pass volume and the accurate-pass tag ratio")
    _style(ax)
    _footer(
        fig,
        f"{len(rows)} players have at least one on-pitch pass. "
        f"{analysis['players_with_undefined_pass_accuracy']} cohort players have no on-pitch pass, so their ratio is blank and they are not plotted at zero. "
        "The tag is the published accurate/not-accurate partition, not a coaching grade.",
    )
    fig.savefig(path, dpi=140)
    return path


def _duel_figure(analysis: dict, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8.2, 7.2))
    rows = [row for row in analysis["played_for_plots"] if row["duels"] > 0]
    labels = [f"{row['label']} ({row['appearances']} app.)" for row in rows]
    fields = [
        ("duel_air", "Air", "#1f4e79"),
        ("duel_ground_attacking", "Ground attacking", "#e07a3d"),
        ("duel_ground_defending", "Ground defending", "#2a9d8f"),
        ("duel_ground_loose", "Ground loose ball", "#9ca3af"),
    ]
    left = [0] * len(rows)
    positions = range(len(rows))
    for field, name, color in fields:
        widths = [row[field] for row in rows]
        ax.barh(list(positions), widths, left=left, color=color, label=name, zorder=2)
        left = [base + width for base, width in zip(left, widths)]
    ax.set_yticks(list(positions))
    ax.set_yticklabels(labels, fontsize=7)
    ax.set_xlabel("Duel events on confirmed on-pitch appearances")
    ax.set_title("Duel subtypes, ordered by confirmed appearances")
    ax.legend(frameon=False, fontsize=8, loc="center left", bbox_to_anchor=(1.01, 0.5))
    _style(ax)
    _footer(
        fig,
        "The order is confirmed appearances, then player id. It is not a ranking. "
        "A duel event is not a unique contest: Wyscout often stores both players. "
        "Counts are not duels won. Players with no on-pitch duel are omitted.",
        right=0.78,
    )
    fig.savefig(path, dpi=140)
    return path


def _draw_pitch(ax) -> None:
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_aspect("equal")
    ax.plot([0, 100, 100, 0, 0], [0, 0, 100, 100, 0], color="#111827", linewidth=1)
    ax.plot([50, 50], [0, 100], color="#111827", linewidth=0.8)
    ax.set_xlabel("Source x (0–100)")
    ax.set_ylabel("Source y (0–100)")


def _shot_map(analysis: dict, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(6.4, 6.2))
    _draw_pitch(ax)
    xs = [point[0] for point in analysis["shot_origins"]]
    ys = [point[1] for point in analysis["shot_origins"]]
    ax.scatter(xs, ys, s=12, alpha=0.45, color="#1f4e79", zorder=2)
    direction = "x = 100 is the attacking direction in the published scale" if analysis["orientation_supports_attacking_x100"] else "attacking direction was not confirmed from shot x"
    ax.set_title("Shot origins for confirmed on-pitch cohort appearances")
    _style(ax)
    ax.grid(False)
    _footer(
        fig,
        f"{len(xs)} shot origins. The point is the first coordinate, not where the shot ended. {direction}. "
        f"Median cohort shot x is {analysis['shot_origin_x_median_cohort']}.",
    )
    fig.savefig(path, dpi=140)
    return path


def _pass_map(analysis: dict, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(6.4, 6.2))
    _draw_pitch(ax)
    xs = [point[0] for point in analysis["pass_starts"]]
    ys = [point[1] for point in analysis["pass_starts"]]
    ax.scatter(xs, ys, s=6, alpha=0.15, color="#e07a3d", zorder=2)
    ax.set_title("Pass start locations for confirmed on-pitch cohort appearances")
    _style(ax)
    ax.grid(False)
    _footer(
        fig,
        f"{len(xs)} pass starts. End points are stored and are not drawn here, so this is not a pass-success map. "
        "Dense areas show where the recorded passes began on the 0–100 scale.",
    )
    fig.savefig(path, dpi=140)
    return path


def _band_figure(analysis: dict, path: Path) -> Path:
    fig, axes = plt.subplots(1, 3, figsize=(9.4, 5.2), sharey=True)
    rows = analysis["exposure_band"]
    labels = [f"{row['label']} ({row['appearances']})" for row in rows]
    positions = range(len(rows))
    series = [
        ("shots", "Shot events", "#1f4e79"),
        ("passes", "Pass attempts", "#e07a3d"),
        ("duels", "Duel events", "#2a9d8f"),
    ]
    for ax, (field, title, color) in zip(axes, series):
        ax.barh(list(positions), [row[field] for row in rows], color=color, zorder=2)
        ax.set_title(title, fontsize=10)
        _style(ax)
    axes[0].set_yticks(list(positions))
    axes[0].set_yticklabels(labels, fontsize=8)
    fig.suptitle(f"Counts for forwards with at least {EXPOSURE_BAND_MIN} confirmed appearances", fontsize=12)
    _footer(
        fig,
        "The band is an exposure screen for illustration, not a quality cutoff and not a shortlist. "
        "Order is appearances, then player id. Minutes inside each appearance are still unknown, so these counts are not per-90 rates.",
    )
    fig.savefig(path, dpi=140)
    return path


def _range_figure(analysis: dict, path: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8.0, 6.4))
    rows = analysis["accuracy_ranges"]
    positions = range(len(rows))
    for index, row in enumerate(rows):
        ax.plot([row["match_min"], row["match_max"]], [index, index], color="#9ca3af", zorder=2)
        ax.scatter([row["season_pass_accuracy"]], [index], color="#e07a3d", zorder=3)
    ax.set_yticks(list(positions))
    ax.set_yticklabels(
        [f"{row['label']} ({row['season_pass_attempts']} passes)" for row in rows],
        fontsize=7,
    )
    ax.set_xlim(0, 1)
    ax.set_xlabel("Accurate-tag passes / pass attempts")
    ax.set_title("Season pass-tag ratio and the match-level range")
    _style(ax)
    _footer(
        fig,
        f"Players with at least {RANGE_MIN_APPEARANCES} confirmed appearances and at least two matches that contain a pass. "
        "The point is the season ratio. The line runs from the lowest to the highest match ratio. "
        "Passes are clustered in matches, so this spread is not a confidence interval for ability.",
    )
    fig.savefig(path, dpi=140)
    return path


def _json_ready(value):
    if isinstance(value, dict):
        return {key: _json_ready(item) for key, item in value.items()}
    if isinstance(value, list):
        if value and isinstance(value[0], list):
            return f"{len(value)} coordinate points omitted from the summary"
        return [_json_ready(item) for item in value]
    if isinstance(value, float):
        return round(value, 6)
    return value


def main() -> None:
    matches, players, events = participation.load_inputs()
    teams = {row["wyId"]: row for row in json.loads((participation.RAW_DIR / "teams.json").read_text(encoding="utf-8"))}
    participation_rows, participation_summary = participation.build_rows(matches, players, events)
    participation.write_outputs(participation_rows, participation_summary)
    tag_map = events_audit.load_tag_name_map(participation.RAW_DIR / "tags2name.csv")
    match_rows, season_rows, feature_summary = features.build_features(participation_rows, events, tag_map)
    features.write_outputs(match_rows, season_rows, feature_summary)
    analysis = build_analysis(match_rows, season_rows, players)
    conflicts = investigate_conflicts(matches, players, events, participation_rows, teams)
    write_figures(analysis, VISUALS)
    payload = {
        "audit": "phase_3a_exploratory",
        "feature_event_balance": feature_summary["event_reconciliation"],
        "cohort": {
            "players": analysis["cohort_players"],
            "with_confirmed_appearance": analysis["players_with_confirmed_appearance"],
            "without_confirmed_appearance": analysis["players_without_confirmed_appearance"],
            "on_pitch_events": analysis["on_pitch_events"],
            "on_pitch_shots": analysis["on_pitch_shots"],
            "on_pitch_passes": analysis["on_pitch_passes"],
            "on_pitch_accurate_passes": analysis["on_pitch_accurate_passes"],
            "on_pitch_duels": analysis["on_pitch_duels"],
        },
        "conflicts": conflicts,
        "conflict_event_count": sum(row["event_count"] for row in conflicts),
        "analysis": _json_ready(analysis),
    }
    PROCESSED.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({
        "cohort": payload["cohort"],
        "conflicts": payload["conflict_event_count"],
        "conflict_players": [row["player_id"] for row in conflicts],
        "figures": [str(VISUALS / name) for name in FIGURES],
    }, indent=2))


if __name__ == "__main__":
    main()
