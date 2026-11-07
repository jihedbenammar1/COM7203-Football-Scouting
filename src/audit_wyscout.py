"""Phase 1A audit of the Figshare soccer match-event metadata.

Reads local files only. It does not download, and it does not modify
``data/raw``. No third-party packages are required.

Run from the repository root:

    py -3 src/audit_wyscout.py

The printed JSON is the source for ``docs/data_audit.md``. A copy is also
written to ``data/processed/phase1a_audit_summary.json`` (gitignored).
"""

from __future__ import annotations

import csv
import hashlib
import json
import zipfile
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = REPO_ROOT / "data" / "raw" / "wyscout"
SUMMARY_PATH = REPO_ROOT / "data" / "processed" / "phase1a_audit_summary.json"

ENGLAND_MEMBER = "matches_England.json"
ENGLAND_COMPETITION_NAME = "English first division"
AGE_REFERENCE = date(2017, 8, 1)
YOUNG_MIN_YEARS = 18
YOUNG_MAX_YEARS = 23

# Role codes observed in players.json. The audit checks every record against
# this map and reports any row that does not match. It is not a position model.
ROLE_CODES = {
    "Goalkeeper": ("GK", "GKP"),
    "Defender": ("DF", "DEF"),
    "Midfielder": ("MD", "MID"),
    "Forward": ("FW", "FWD"),
}

POSITION_KEYS = {
    "subRole",
    "subrole",
    "position",
    "positions",
    "detailedPosition",
    "role",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def md5_file(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_matches_zip(path: Path) -> tuple[dict[str, list], list[dict]]:
    """Return parsed match lists and uncompressed member fingerprints.

    Member JSON is parsed one file at a time. The events archive is not read
    here. ``ZipFile.read`` decompresses a member, which for these match files
    is about 1–2 MB each.
    """
    parsed: dict[str, list] = {}
    members: list[dict] = []
    with zipfile.ZipFile(path) as archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            payload = archive.read(info)
            parsed[info.filename] = json.loads(payload.decode("utf-8"))
            members.append(
                {
                    "name": info.filename,
                    "uncompressed_bytes": info.file_size,
                    "compressed_bytes": info.compress_size,
                    "sha256": sha256_bytes(payload),
                }
            )
    return parsed, members


def parse_iso_date(value) -> date | None:
    if not isinstance(value, str) or value == "":
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def parse_dateutc(value) -> datetime | None:
    if not isinstance(value, str) or value == "":
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None


def completed_years(birth: date, on: date) -> int:
    """Full years of age on ``on``. A birthday on that date counts as reached."""
    years = on.year - birth.year
    if (on.month, on.day) < (birth.month, birth.day):
        years -= 1
    return years


def is_young(age: int) -> bool:
    return YOUNG_MIN_YEARS <= age <= YOUNG_MAX_YEARS


def kind_name(value) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "float"
    if isinstance(value, str):
        return "empty_str" if value == "" else "str"
    if isinstance(value, list):
        return "list"
    if isinstance(value, dict):
        return "dict"
    return type(value).__name__


def field_profile(records: list[dict], keys: list[str] | None = None) -> dict:
    """Count presence and JSON types for each key. Does not list raw names."""
    if keys is None:
        found = set()
        for record in records:
            found.update(record.keys())
        keys = sorted(found)
    profile = {}
    for key in keys:
        kinds: Counter[str] = Counter()
        missing = 0
        for record in records:
            if key not in record:
                missing += 1
                continue
            kinds[kind_name(record[key])] += 1
        profile[key] = {
            "present": len(records) - missing,
            "missing_key": missing,
            "types": dict(kinds),
        }
    return profile


def limited_values(records: list[dict], key: str, limit: int = 15) -> dict:
    """Return the value counts when a field has few distinct values."""
    counts: Counter[str] = Counter()
    for record in records:
        if key not in record:
            counts["<missing key>"] += 1
            continue
        value = record[key]
        if isinstance(value, (dict, list)):
            counts["<" + kind_name(value) + ">"] += 1
        else:
            counts[repr(value)] += 1
    if len(counts) > limit:
        return {"distinct": len(counts), "listed": False}
    return {"distinct": len(counts), "listed": True, "counts": dict(counts)}


def team_blocks(match: dict) -> list[dict]:
    teams_data = match.get("teamsData")
    if isinstance(teams_data, dict):
        return [block for block in teams_data.values() if isinstance(block, dict)]
    if isinstance(teams_data, list):
        return [block for block in teams_data if isinstance(block, dict)]
    return []


def formation_rows(block: dict, group: str) -> list[dict]:
    formation = block.get("formation")
    if not isinstance(formation, dict):
        return []
    rows = formation.get(group)
    if not isinstance(rows, list):
        return []
    return [row for row in rows if isinstance(row, dict)]


def _string_code_summary(counts: Counter) -> dict:
    """Summarise a Counter keyed by repr(value) for string fields like ``redCards``."""
    zero_rows = counts.get(repr("0"), 0) + counts.get(repr(0), 0)
    parsed: list[int] = []
    unparsed = 0
    for key, count in counts.items():
        if key in {repr("0"), repr(0)}:
            continue
        text = key[1:-1] if key.startswith("'") and key.endswith("'") else key
        if text.isdigit():
            parsed.extend([int(text)] * count)
        else:
            unparsed += count
    return {
        "rows_stored_as_zero": zero_rows,
        "nonzero_numeric_rows": len(parsed),
        "nonzero_min": min(parsed) if parsed else None,
        "nonzero_max": max(parsed) if parsed else None,
        "nonzero_values_include_1": 1 in parsed,
        "unparsed_rows": unparsed,
    }


def card_count(value) -> int | None:
    """Parse a lineup card field. Returns None when the stored value is not a number.

    Observed values include the strings ``"0"`` and ``"1"`` and the string
    ``"null"``. This helper is only for the audit counts. It is not a minutes model.
    """
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        text = value.strip()
        if text.isdigit() or (text.startswith("-") and text[1:].isdigit()):
            return int(text)
    return None


def select_england(competitions: list[dict]) -> dict:
    found = [row for row in competitions if row.get("name") == ENGLAND_COMPETITION_NAME]
    if len(found) != 1:
        raise RuntimeError(
            f"Expected one competition named {ENGLAND_COMPETITION_NAME!r}, found {len(found)}."
        )
    return found[0]


def index_by_wyid(records: list[dict]) -> tuple[dict, list]:
    index: dict = {}
    duplicates: list = []
    for record in records:
        wy_id = record.get("wyId")
        if wy_id in index:
            duplicates.append(wy_id)
        else:
            index[wy_id] = record
    return index, duplicates


def date_span(matches: list[dict]) -> dict:
    parsed = []
    failed = 0
    for match in matches:
        value = parse_dateutc(match.get("dateutc"))
        if value is None:
            failed += 1
        else:
            parsed.append(value)
    if not parsed:
        return {"parsed": 0, "failed": failed, "min": None, "max": None}
    return {
        "parsed": len(parsed),
        "failed": failed,
        "min": min(parsed).isoformat(sep=" "),
        "max": max(parsed).isoformat(sep=" "),
    }


def audit_match_file(name: str, matches: list[dict]) -> dict:
    competition_ids = Counter(match.get("competitionId") for match in matches)
    season_ids = Counter(match.get("seasonId") for match in matches)
    statuses = Counter(match.get("status") for match in matches)
    durations = Counter(match.get("duration") for match in matches)
    wy_ids = [match.get("wyId") for match in matches]
    return {
        "file": name,
        "matches": len(matches),
        "competition_ids": {str(key): value for key, value in competition_ids.items()},
        "season_ids": {str(key): value for key, value in season_ids.items()},
        "status": {str(key): value for key, value in statuses.items()},
        "duration": {str(key): value for key, value in durations.items()},
        "duplicate_match_ids": len(wy_ids) - len(set(wy_ids)),
        "dates_utc": date_span(matches),
    }


def appearance_sets(matches: list[dict]) -> dict[str, set]:
    """Player ids seen in an England squad list, a starting lineup, or a sub-on."""
    squad: set = set()
    started: set = set()
    subbed_on: set = set()
    for match in matches:
        for block in team_blocks(match):
            for row in formation_rows(block, "lineup"):
                player_id = row.get("playerId")
                squad.add(player_id)
                started.add(player_id)
            for row in formation_rows(block, "bench"):
                squad.add(row.get("playerId"))
            for row in formation_rows(block, "substitutions"):
                squad.add(row.get("playerIn"))
                subbed_on.add(row.get("playerIn"))
    squad.discard(None)
    started.discard(None)
    subbed_on.discard(None)
    return {"squad": squad, "started": started, "subbed_on": subbed_on}


def audit_england_structure(matches: list[dict], player_ids: set, team_ids: set) -> dict:
    """Check lineup, bench, and substitution structure for one competition."""
    issues: dict[str, int] = Counter()
    examples: dict[str, list] = defaultdict(list)
    minute_bins = Counter()
    minute_types = Counter()
    lineup_lengths = Counter()
    bench_lengths = Counter()
    substitution_lengths = Counter()
    referee_lengths = Counter()
    side_pairs = Counter()
    goal_values = Counter()
    own_goal_values = Counter()
    red_values = Counter()
    yellow_values = Counter()
    red_in_lineup = 0
    red_in_lineup_without_sub_off = 0
    red_on_bench = 0
    player_teams: dict = defaultdict(set)
    lineup_keys: set[str] = set()
    bench_keys: set[str] = set()
    substitution_keys: set[str] = set()
    team_block_keys: set[str] = set()
    formation_keys: set[str] = set()
    missing_player_ids: set = set()
    missing_team_ids: set = set()
    minute_values: list[int] = []
    winner_conflicts: list[dict] = []

    def note(code: str, match_id) -> None:
        issues[code] += 1
        if len(examples[code]) < 3:
            examples[code].append(match_id)

    def minute_bin(minute: int) -> str:
        if minute < 1:
            return "below_1"
        if minute <= 44:
            return "1_to_44"
        if minute <= 50:
            return "45_to_50"
        if minute <= 89:
            return "51_to_89"
        if minute <= 95:
            return "90_to_95"
        return "96_or_more"

    for match in matches:
        match_id = match.get("wyId")
        blocks = team_blocks(match)
        if len(blocks) != 2:
            note("team_blocks_not_2", match_id)
        sides = []
        for block in blocks:
            team_block_keys.update(block.keys())
            team_id = block.get("teamId")
            sides.append(block.get("side"))
            if team_id not in team_ids:
                missing_team_ids.add(team_id)
                note("team_id_missing_from_teams_file", match_id)
            teams_data = match.get("teamsData")
            if isinstance(teams_data, dict) and str(team_id) not in teams_data:
                note("teamsdata_key_differs_from_team_id", match_id)
            if block.get("hasFormation") != 1:
                note("has_formation_not_1", match_id)
            formation = block.get("formation")
            if not isinstance(formation, dict):
                note("formation_not_object", match_id)
                continue
            formation_keys.update(formation.keys())
            lineup = formation_rows(block, "lineup")
            bench = formation_rows(block, "bench")
            raw_subs = formation.get("substitutions")
            if raw_subs == "null":
                note("substitutions_string_null", match_id)
                subs = []
            else:
                subs = formation_rows(block, "substitutions")
                if not isinstance(raw_subs, list):
                    note("substitutions_not_a_list", match_id)
            lineup_lengths[len(lineup)] += 1
            bench_lengths[len(bench)] += 1
            substitution_lengths[len(subs)] += 1
            if len(lineup) != 11:
                note("lineup_not_11", match_id)
            if len(subs) > 3:
                note("more_than_3_substitution_rows", match_id)

            lineup_ids = []
            bench_ids = []
            for row in lineup:
                lineup_keys.update(row.keys())
                lineup_ids.append(row.get("playerId"))
                player_teams[row.get("playerId")].add(team_id)
                goal_values[repr(row.get("goals"))] += 1
                own_goal_values[repr(row.get("ownGoals"))] += 1
                red_values[repr(row.get("redCards"))] += 1
                yellow_values[repr(row.get("yellowCards"))] += 1
                if row.get("playerId") not in player_ids:
                    missing_player_ids.add(row.get("playerId"))
                    note("lineup_player_missing_from_players_file", match_id)
                if card_count(row.get("redCards")) not in (None, 0):
                    red_in_lineup += 1
            for row in bench:
                bench_keys.update(row.keys())
                bench_ids.append(row.get("playerId"))
                player_teams[row.get("playerId")].add(team_id)
                if row.get("playerId") not in player_ids:
                    missing_player_ids.add(row.get("playerId"))
                    note("bench_player_missing_from_players_file", match_id)
                if card_count(row.get("redCards")) not in (None, 0):
                    red_on_bench += 1
                    note("nonzero_redcards_on_bench_row", match_id)

            if len(lineup_ids) != len(set(lineup_ids)):
                note("duplicate_player_in_lineup", match_id)
            if len(bench_ids) != len(set(bench_ids)):
                note("duplicate_player_on_bench", match_id)
            overlap = set(lineup_ids) & set(bench_ids)
            if overlap:
                note("player_in_lineup_and_bench", match_id)

            outgoing = []
            incoming = [row.get("playerIn") for row in subs]
            for row in subs:
                substitution_keys.update(row.keys())
                player_in = row.get("playerIn")
                player_out = row.get("playerOut")
                minute = row.get("minute")
                minute_types[kind_name(minute)] += 1
                outgoing.append(player_out)
                if not isinstance(minute, int) or isinstance(minute, bool):
                    note("substitution_minute_not_int", match_id)
                else:
                    minute_values.append(minute)
                    minute_bins[minute_bin(minute)] += 1
                    if minute > 90:
                        note("substitution_rows_with_minute_over_90", match_id)
                if player_out not in lineup_ids:
                    if player_out in incoming:
                        note("player_out_is_also_player_in", match_id)
                    else:
                        note("player_out_not_in_lineup", match_id)
                if player_in not in bench_ids:
                    note("player_in_not_on_bench", match_id)
                if player_in in lineup_ids:
                    note("player_in_already_in_lineup", match_id)
                for person_id in (player_in, player_out):
                    if person_id not in player_ids:
                        missing_player_ids.add(person_id)
                        note("substitution_player_missing_from_players_file", match_id)
            if len(outgoing) != len(set(outgoing)):
                note("same_player_subbed_off_twice", match_id)
            if len(incoming) != len(set(incoming)):
                note("same_player_subbed_on_twice", match_id)

            sent_off_ids = {
                row.get("playerId")
                for row in lineup
                if card_count(row.get("redCards")) not in (None, 0)
            }
            for player_id in sent_off_ids:
                if player_id not in outgoing:
                    red_in_lineup_without_sub_off += 1
                    note("nonzero_redcards_not_subbed_off", match_id)

        side_pairs[tuple(sorted(str(side) for side in sides))] += 1
        referee_lengths[len(match.get("referees") or [])] += 1
        scores = []
        score_ok = True
        for block in blocks:
            score = block.get("score")
            if not isinstance(score, int) or isinstance(score, bool):
                score_ok = False
                note("score_not_int", match_id)
            else:
                scores.append((block.get("teamId"), score, block.get("side")))
        if score_ok and len(scores) == 2:
            ordered = sorted(scores, key=lambda item: 0 if item[2] == "home" else 1)
            home_id, home_score, _home_side = ordered[0]
            away_id, away_score, _away_side = ordered[1]
            winner = match.get("winner")
            disagrees = (
                (home_score > away_score and winner != home_id)
                or (away_score > home_score and winner != away_id)
                or (home_score == away_score and winner != 0)
            )
            if disagrees:
                note("winner_disagrees_with_score", match_id)
                if len(winner_conflicts) < 5:
                    winner_conflicts.append(
                        {
                            "wyId": match_id,
                            "label": match.get("label"),
                            "winner": winner,
                            "teams": [
                                {
                                    "teamId": block.get("teamId"),
                                    "side": block.get("side"),
                                    "score": block.get("score"),
                                    "scoreHT": block.get("scoreHT"),
                                    "scoreET": block.get("scoreET"),
                                    "scoreP": block.get("scoreP"),
                                }
                                for block in blocks
                            ],
                        }
                    )

    multi_team_players = sum(1 for teams in player_teams.values() if len(teams) > 1)
    return {
        "team_block_keys": sorted(team_block_keys),
        "formation_keys": sorted(formation_keys),
        "lineup_row_keys": sorted(lineup_keys),
        "bench_row_keys": sorted(bench_keys),
        "substitution_row_keys": sorted(substitution_keys),
        "position_like_keys_found": sorted(
            (lineup_keys | bench_keys | substitution_keys | formation_keys) & POSITION_KEYS
        ),
        "issue_counts": dict(issues),
        "issue_example_match_ids": {key: value for key, value in examples.items()},
        "lineup_length_counts": {str(key): value for key, value in sorted(lineup_lengths.items())},
        "bench_length_counts": {str(key): value for key, value in sorted(bench_lengths.items())},
        "substitution_length_counts": {
            str(key): value for key, value in sorted(substitution_lengths.items())
        },
        "minute_type_counts": dict(minute_types),
        "minute_bins": dict(minute_bins),
        "side_pair_counts": {str(key): value for key, value in side_pairs.items()},
        "referee_list_length_counts": {
            str(key): value for key, value in sorted(referee_lengths.items())
        },
        "lineup_goals_values": dict(goal_values),
        "lineup_own_goals_values": dict(own_goal_values),
        "lineup_red_card_summary": _string_code_summary(red_values),
        "lineup_yellow_card_summary": _string_code_summary(yellow_values),
        "substitution_minute_min": min(minute_values) if minute_values else None,
        "substitution_minute_max": max(minute_values) if minute_values else None,
        "nonzero_redcards_lineup_rows": red_in_lineup,
        "nonzero_redcards_lineup_rows_not_subbed_off": red_in_lineup_without_sub_off,
        "nonzero_redcards_bench_rows": red_on_bench,
        "winner_score_conflicts": winner_conflicts,
        "players_appearing_for_more_than_one_team": multi_team_players,
        "missing_player_ids": sorted(pid for pid in missing_player_ids if pid is not None),
        "missing_team_ids": sorted(tid for tid in missing_team_ids if tid is not None),
    }


def _bench_only_null_sub_exposure(
    matches: list[dict],
    players_by_id: dict,
    squad_ids: set,
    started_ids: set,
    subbed_on_ids: set,
) -> int:
    """Young reference-date forwards who are bench-only and sit on a null sub list.

    A substitution list stored as the string ``null`` could hide a coming-on.
    This count checks whether that gap touches the bench-only part of the
    proposed cohort.
    """
    bench_only = set()
    for player_id in squad_ids:
        player = players_by_id.get(player_id)
        if player is None:
            continue
        role = player.get("role") if isinstance(player.get("role"), dict) else {}
        if role.get("name") != "Forward":
            continue
        birth = parse_iso_date(player.get("birthDate"))
        if birth is None or not is_young(completed_years(birth, AGE_REFERENCE)):
            continue
        if player_id in started_ids or player_id in subbed_on_ids:
            continue
        bench_only.add(player_id)
    exposed = set()
    for match in matches:
        for block in team_blocks(match):
            formation = block.get("formation")
            if not isinstance(formation, dict) or formation.get("substitutions") != "null":
                continue
            for row in formation_rows(block, "bench"):
                if row.get("playerId") in bench_only:
                    exposed.add(row.get("playerId"))
    return len(exposed)


def cohort_counts(
    players_by_id: dict,
    squad_ids: set,
    started_ids: set,
    subbed_on_ids: set,
    england_team_ids: set,
    on_dates: dict[str, date],
) -> dict:
    """Count young forwards under explicit, alternative rules.

    Central strikers are not counted: the files have no such label.
    """
    results = {}
    forwards_in_squad = []
    unparsed_birth_in_squad = 0
    role_mismatches = 0
    for player_id in squad_ids:
        player = players_by_id.get(player_id)
        if player is None:
            continue
        role = player.get("role") if isinstance(player.get("role"), dict) else {}
        if role.get("name") == "Forward" and (role.get("code2"), role.get("code3")) != ROLE_CODES["Forward"]:
            role_mismatches += 1
        if role.get("name") != "Forward":
            continue
        birth = parse_iso_date(player.get("birthDate"))
        if birth is None:
            unparsed_birth_in_squad += 1
            continue
        forwards_in_squad.append((player_id, birth, player.get("currentTeamId")))

    for label, on_date in on_dates.items():
        young_ids = [
            player_id
            for player_id, birth, _team in forwards_in_squad
            if is_young(completed_years(birth, on_date))
        ]
        young_set = set(young_ids)
        started = young_set & started_ids
        subbed = young_set & subbed_on_ids
        results[label] = {
            "date": on_date.isoformat(),
            "squad_forwards_aged_18_to_23": len(young_set),
            "started_only": len(started - subbed),
            "substitute_only": len(subbed - started),
            "both_started_and_came_on": len(started & subbed),
            "bench_only": len(young_set - started_ids - subbed_on_ids),
        }

    current_team_young = 0
    for player in players_by_id.values():
        role = player.get("role") if isinstance(player.get("role"), dict) else {}
        if role.get("name") != "Forward":
            continue
        if player.get("currentTeamId") not in england_team_ids:
            continue
        birth = parse_iso_date(player.get("birthDate"))
        if birth is None:
            continue
        if is_young(completed_years(birth, AGE_REFERENCE)):
            current_team_young += 1

    ref_ids = {
        player_id
        for player_id, birth, _team in forwards_in_squad
        if is_young(completed_years(birth, AGE_REFERENCE))
    }
    last_date = on_dates["last_observed_england_dateutc"]
    last_ids = {
        player_id
        for player_id, birth, _team in forwards_in_squad
        if is_young(completed_years(birth, last_date))
    }
    age_histogram = Counter(
        completed_years(birth, AGE_REFERENCE) for _pid, birth, _team in forwards_in_squad
    )
    return {
        "definition": {
            "competition": ENGLAND_COMPETITION_NAME,
            "players": "playerId in formation.lineup or formation.bench, or playerIn",
            "forward": "players.json role.name == 'Forward'",
            "age": (
                f"completed years on the stated date, inclusive "
                f"{YOUNG_MIN_YEARS} to {YOUNG_MAX_YEARS}"
            ),
            "age_reference_proposal": AGE_REFERENCE.isoformat(),
            "central_striker": "not calculated; no source field",
        },
        "squad_forwards_with_parsed_birth_date": len(forwards_in_squad),
        "squad_forwards_with_unparsed_birth_date": unparsed_birth_in_squad,
        "forward_code_mismatches_in_squad": role_mismatches,
        "age_on_reference_histogram_squad_forwards": {
            str(age): count for age, count in sorted(age_histogram.items())
        },
        "by_date": results,
        "in_reference_cohort_not_in_last_date_cohort": len(ref_ids - last_ids),
        "in_last_date_cohort_not_in_reference_cohort": len(last_ids - ref_ids),
        "current_team_forwards_aged_18_to_23_on_reference": current_team_young,
        "reference_cohort_also_current_england_team": sum(
            1
            for player_id, _birth, team_id in forwards_in_squad
            if player_id in ref_ids and team_id in england_team_ids
        ),
    }


def scan_name_map(path: Path) -> dict:
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    header = rows[0] if rows else []
    body = rows[1:]
    flat = " ".join(cell for row in body for cell in row).casefold()
    label_column = body
    labels = [row[1] if len(row) > 1 else "" for row in label_column]
    # eventid2name has no separate label column; keep every cell for the scan above.
    return {
        "rows_excluding_header": len(body),
        "header": header,
        "second_column": labels,
        "text_mentions_expected_goals_or_xg": ("xg" in flat or "expected" in flat),
        "text_mentions_market_or_price": ("market" in flat or "price" in flat),
        "text_mentions_assist": "assist" in flat,
    }


def build_report() -> dict:
    competitions = load_json(RAW_DIR / "competitions.json")
    teams = load_json(RAW_DIR / "teams.json")
    players = load_json(RAW_DIR / "players.json")
    matches_by_file, members = load_matches_zip(RAW_DIR / "matches.zip")
    england_competition = select_england(competitions)
    england_matches = matches_by_file[ENGLAND_MEMBER]
    players_by_id, duplicate_player_ids = index_by_wyid(players)
    teams_by_id, duplicate_team_ids = index_by_wyid(teams)

    competition_ids_in_matches = {}
    for name, matches in matches_by_file.items():
        competition_ids_in_matches[name] = sorted(
            {match.get("competitionId") for match in matches}
        )

    birth_unparsed = 0
    birth_dates = []
    role_names = Counter()
    role_mismatches = []
    current_team_kinds = Counter()
    current_team_strings = Counter()
    national_team_kinds = Counter()
    national_null_string = 0
    height_zero = 0
    weight_zero = 0
    for player in players:
        role = player.get("role") if isinstance(player.get("role"), dict) else {}
        role_name = role.get("name")
        role_names[role_name] += 1
        expected = ROLE_CODES.get(role_name)
        if expected != (role.get("code2"), role.get("code3")):
            role_mismatches.append(player.get("wyId"))
        birth = parse_iso_date(player.get("birthDate"))
        if birth is None:
            birth_unparsed += 1
        else:
            birth_dates.append(birth)
        current = player.get("currentTeamId")
        current_team_kinds[kind_name(current)] += 1
        if isinstance(current, str):
            current_team_strings[current] += 1
        national_team_kinds[kind_name(player.get("currentNationalTeamId"))] += 1
        if player.get("currentNationalTeamId") == "null":
            national_null_string += 1
        if player.get("height") == 0:
            height_zero += 1
        if player.get("weight") == 0:
            weight_zero += 1

    player_keys = set().union(*(set(player) for player in players))
    structure = audit_england_structure(
        england_matches, set(players_by_id), set(teams_by_id)
    )
    appearances = appearance_sets(england_matches)
    squad_ages = []
    squad_missing_player_record = []
    for player_id in appearances["squad"]:
        player = players_by_id.get(player_id)
        if player is None:
            squad_missing_player_record.append(player_id)
            continue
        birth = parse_iso_date(player.get("birthDate"))
        if birth is not None:
            squad_ages.append(completed_years(birth, AGE_REFERENCE))
    england_team_ids = set()
    for match in england_matches:
        for block in team_blocks(match):
            england_team_ids.add(block.get("teamId"))

    span = date_span(england_matches)
    first_day = datetime.strptime(span["min"], "%Y-%m-%d %H:%M:%S").date()
    last_day = datetime.strptime(span["max"], "%Y-%m-%d %H:%M:%S").date()
    null_sub_exposure = _bench_only_null_sub_exposure(
        england_matches,
        players_by_id,
        appearances["squad"],
        appearances["started"],
        appearances["subbed_on"],
    )
    cohort = cohort_counts(
        players_by_id,
        appearances["squad"],
        appearances["started"],
        appearances["subbed_on"],
        england_team_ids,
        {
            "proposed_reference_1_aug_2017": AGE_REFERENCE,
            "first_observed_england_dateutc": first_day,
            "last_observed_england_dateutc": last_day,
        },
    )
    cohort["bench_only_reference_forwards_on_null_substitution_team"] = null_sub_exposure

    gameweeks = [match.get("gameweek") for match in england_matches]
    gameweek_set = {week for week in gameweeks if isinstance(week, int)}
    events_path = RAW_DIR / "events.zip"
    event_listing = None
    if events_path.exists():
        with zipfile.ZipFile(events_path) as archive:
            event_listing = [
                {
                    "name": info.filename,
                    "uncompressed_bytes": info.file_size,
                    "compressed_bytes": info.compress_size,
                }
                for info in archive.infolist()
                if not info.is_dir()
            ]

    area_id_types = Counter(kind_name(row.get("area", {}).get("id")) for row in competitions)
    return {
        "audit": "phase_1a_wyscout_metadata",
        "england_competition": {
            "name": england_competition.get("name"),
            "wyId": england_competition.get("wyId"),
            "format": england_competition.get("format"),
            "type": england_competition.get("type"),
            "area": england_competition.get("area"),
        },
        "files_read": {
            "competitions": len(competitions),
            "teams": len(teams),
            "players": len(players),
            "match_members": members,
        },
        "competitions": competitions,
        "competition_area_id_types": dict(area_id_types),
        "match_files": [audit_match_file(name, matches) for name, matches in sorted(matches_by_file.items())],
        "match_file_competition_ids": {
            name: ids for name, ids in sorted(competition_ids_in_matches.items())
        },
        "teams": {
            "records": len(teams),
            "duplicate_wyId": duplicate_team_ids,
            "keys": sorted(set().union(*(set(team) for team in teams))),
            "types": dict(Counter(team.get("type") for team in teams)),
            "field_profile": field_profile(teams),
        },
        "players": {
            "records": len(players),
            "duplicate_wyId": duplicate_player_ids,
            "keys": sorted(player_keys),
            "position_like_keys_found": sorted(player_keys & POSITION_KEYS),
            "role_name_counts": dict(role_names),
            "role_code_mismatch_wyIds": role_mismatches[:10],
            "role_code_mismatch_count": len(role_mismatches),
            "birth_date_unparsed": birth_unparsed,
            "birth_date_min": min(birth_dates).isoformat() if birth_dates else None,
            "birth_date_max": max(birth_dates).isoformat() if birth_dates else None,
            "current_team_id_types": dict(current_team_kinds),
            "current_team_id_string_values": dict(current_team_strings),
            "current_national_team_id_types": dict(national_team_kinds),
            "current_national_team_id_string_null": national_null_string,
            "height_zero": height_zero,
            "weight_zero": weight_zero,
            "foot_values": limited_values(players, "foot"),
            "middle_name_values": limited_values(players, "middleName"),
            "field_profile": field_profile(players),
        },
        "england_matches": {
            "file": ENGLAND_MEMBER,
            "records": len(england_matches),
            "match_keys": sorted(set().union(*(set(match) for match in england_matches))),
            "distinct_teams": len(england_team_ids),
            "team_ids_missing_from_teams_file": sorted(
                tid for tid in england_team_ids if tid not in teams_by_id
            ),
            "gameweek_min": min(gameweek_set) if gameweek_set else None,
            "gameweek_max": max(gameweek_set) if gameweek_set else None,
            "missing_gameweeks_1_to_38": sorted(set(range(1, 39)) - gameweek_set),
            "squad_player_ids": len(appearances["squad"]),
            "squad_age_on_2017_08_01_min": min(squad_ages) if squad_ages else None,
            "squad_age_on_2017_08_01_max": max(squad_ages) if squad_ages else None,
            "squad_ids_missing_player_record": sorted(squad_missing_player_record),
            "players_with_a_start": len(appearances["started"]),
            "players_subbed_on_at_least_once": len(appearances["subbed_on"]),
            "structure": structure,
        },
        "cohort": cohort,
        "name_maps": {
            "eventid2name.csv": scan_name_map(RAW_DIR / "eventid2name.csv"),
            "tags2name.csv": scan_name_map(RAW_DIR / "tags2name.csv"),
        },
        "events_zip": {
            "present": events_path.exists(),
            "members_listed_without_parsing_json": event_listing,
            "note": (
                "Member names only. Event JSON is not loaded, so event fields, "
                "goals, assists, and xG are not audited from match events."
            ),
        },
        "local_checksums": {
            "competitions.json": {
                "bytes": (RAW_DIR / "competitions.json").stat().st_size,
                "sha256": sha256_file(RAW_DIR / "competitions.json"),
                "md5": md5_file(RAW_DIR / "competitions.json"),
            },
            "teams.json": {
                "bytes": (RAW_DIR / "teams.json").stat().st_size,
                "sha256": sha256_file(RAW_DIR / "teams.json"),
                "md5": md5_file(RAW_DIR / "teams.json"),
            },
            "players.json": {
                "bytes": (RAW_DIR / "players.json").stat().st_size,
                "sha256": sha256_file(RAW_DIR / "players.json"),
                "md5": md5_file(RAW_DIR / "players.json"),
            },
            "matches.zip": {
                "bytes": (RAW_DIR / "matches.zip").stat().st_size,
                "sha256": sha256_file(RAW_DIR / "matches.zip"),
                "md5": md5_file(RAW_DIR / "matches.zip"),
            },
            "eventid2name.csv": {
                "bytes": (RAW_DIR / "eventid2name.csv").stat().st_size,
                "sha256": sha256_file(RAW_DIR / "eventid2name.csv"),
                "md5": md5_file(RAW_DIR / "eventid2name.csv"),
            },
            "tags2name.csv": {
                "bytes": (RAW_DIR / "tags2name.csv").stat().st_size,
                "sha256": sha256_file(RAW_DIR / "tags2name.csv"),
                "md5": md5_file(RAW_DIR / "tags2name.csv"),
            },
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
