"""Phase 2C feature tests.

Synthetic cases are labelled and do not come from the Wyscout files.
The England test rebuilds features from the local match and event files.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import audit_england_events as events_audit  # noqa: E402
import build_player_features as features  # noqa: E402
import build_player_participation as participation  # noqa: E402

TAG_MAP = {
    101: "Goal",
    301: "assist",
    302: "keyPass",
    1801: "accurate",
    1802: "not accurate",
}


def _participation(player_id, status, match_id=1, team_id=10, cohort=False):
    certainty = {
        "started": "confirmed_on_pitch",
        "substitute_on": "confirmed_on_pitch",
        "unused_substitute": "confirmed_unused",
        "unknown_bench": "uncertain",
    }[status]
    return {
        "match_id": match_id,
        "team_id": team_id,
        "player_id": player_id,
        "competition_id": 364,
        "season_id": 181150,
        "participation_status": status,
        "participation_certainty": certainty,
        "in_provisional_young_forward_cohort": cohort,
    }


def _event(name, player_id, tags=None, positions=None, match_id=1, team_id=10, subtype=None):
    return {
        "eventName": name,
        "subEventName": subtype,
        "playerId": player_id,
        "matchId": match_id,
        "teamId": team_id,
        "tags": [{"id": tag_id} for tag_id in (tags or [])],
        "positions": positions if positions is not None else [{"x": 1, "y": 2}, {"x": 3, "y": 4}],
    }


class SyntheticFeatureTest(unittest.TestCase):
    def test_zero_denominator_ratio_is_undefined_not_zero(self):
        self.assertIsNone(features.ratio(0, 0))
        self.assertIsNone(features.ratio(3, 0))
        self.assertEqual(features.ratio(0, 4), 0.0)

    def test_confirmed_appearance_with_zero_events_is_retained(self):
        rows, season, summary = features.build_features(
            [_participation(1, "started", cohort=True)],
            [],
            TAG_MAP,
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["event_count"], 0)
        self.assertEqual(rows[0]["exposure_class"], "confirmed_on_pitch")
        self.assertTrue(rows[0]["performance_comparable"])
        self.assertIsNone(rows[0]["pass_accuracy"])
        self.assertEqual(rows[0]["pass_accuracy_denominator"], 0)
        self.assertIsNone(rows[0]["shot_share_of_events"])
        self.assertIsNone(rows[0]["minutes_played"])
        self.assertIn("confirmed_appearance_with_zero_events", rows[0]["quality_flags"])
        self.assertEqual(season[0]["confirmed_on_pitch_appearances"], 1)
        self.assertEqual(season[0]["event_count"], 0)
        self.assertFalse(season[0]["no_on_pitch_exposure"])
        self.assertEqual(summary["confirmed_on_pitch_with_zero_events"], 1)
        self.assertNotIn("per_90", summary)

    def test_unused_events_stay_off_the_on_pitch_season_total(self):
        # Synthetic: the same player has one real appearance and one unused row that still has a pass.
        participation_rows = [
            _participation(1, "started", match_id=1, cohort=True),
            _participation(1, "unused_substitute", match_id=2, cohort=True),
        ]
        events = [
            _event("Pass", 1, tags=[1801], match_id=1),
            _event("Shot", 1, tags=[101], match_id=2, positions=[{"x": 90, "y": 50}]),
        ]
        rows, season, summary = features.build_features(participation_rows, events, TAG_MAP)
        unused = next(row for row in rows if row["match_id"] == 2)
        self.assertEqual(unused["exposure_class"], "confirmed_unused")
        self.assertFalse(unused["performance_comparable"])
        self.assertEqual(unused["shot_count"], 1)
        self.assertIn("unused_row_has_events", unused["quality_flags"])
        self.assertEqual(season[0]["event_count"], 1)
        self.assertEqual(season[0]["shot_count"], 0)
        self.assertEqual(season[0]["pass_attempts"], 1)
        self.assertEqual(season[0]["pass_accuracy"], 1.0)
        self.assertEqual(summary["unused_row_event_count"], 1)
        self.assertEqual(summary["confirmed_on_pitch_event_count"], 1)

    def test_unknown_bench_is_not_forced_to_unused_or_zero_exposure(self):
        rows, season, _summary = features.build_features(
            [_participation(7, "unknown_bench")],
            [_event("Pass", 7, tags=[1802])],
            TAG_MAP,
        )
        self.assertEqual(rows[0]["participation_status"], "unknown_bench")
        self.assertEqual(rows[0]["exposure_class"], "uncertain")
        self.assertFalse(rows[0]["performance_comparable"])
        self.assertEqual(rows[0]["pass_attempts"], 1)
        self.assertEqual(rows[0]["inaccurate_passes"], 1)
        self.assertIn("unknown_row_has_events", rows[0]["quality_flags"])
        self.assertEqual(season[0]["unknown_participation_rows"], 1)
        self.assertEqual(season[0]["unused_substitute_rows"], 0)
        self.assertTrue(season[0]["no_on_pitch_exposure"])
        self.assertEqual(season[0]["event_count"], 0)
        self.assertIsNone(season[0]["pass_accuracy"])

    def test_player_id_zero_is_excluded_from_player_rows_and_kept_in_the_balance(self):
        rows, _season, summary = features.build_features(
            [_participation(4, "started")],
            [
                _event("Pass", 4, tags=[1801]),
                _event("Duel", 0, match_id=1, team_id=10, subtype="Air duel"),
            ],
            TAG_MAP,
        )
        self.assertEqual([row["player_id"] for row in rows], [4])
        self.assertEqual(rows[0]["event_count"], 1)
        self.assertEqual(rows[0]["duel_count"], 0)
        balance = summary["event_reconciliation"]
        self.assertEqual(balance["events_in_file"], 2)
        self.assertEqual(balance["player_id_zero_events"], 1)
        self.assertEqual(balance["balance"], 2)
        self.assertEqual(summary["player_zero_excluded_from_players"]["duels"], 1)

    def test_tags_do_not_create_a_second_event_or_a_goal_from_a_save(self):
        rows, _season, _summary = features.build_features(
            [_participation(5, "substitute_on")],
            [
                _event("Pass", 5, tags=[1801, 302, 301]),
                _event("Save attempt", 5, tags=[101], positions=[{"x": 5, "y": 50}]),
                _event("Shot", 5, tags=[101], positions=[{"x": 88, "y": 40}, {"x": 100, "y": 50}]),
                _event("Duel", 5, subtype="Ground attacking duel"),
                _event("Duel", 5, subtype="Air duel"),
            ],
            TAG_MAP,
        )
        row = rows[0]
        self.assertEqual(row["event_count"], 5)
        self.assertEqual(row["pass_attempts"], 1)
        self.assertEqual(row["accurate_passes"] + row["inaccurate_passes"], row["pass_attempts"])
        self.assertEqual(row["keypass_tag_count"], 1)
        self.assertEqual(row["keypass_by_event_type"], "Pass:1")
        self.assertEqual(row["assist_tag_count"], 1)
        self.assertEqual(row["assist_by_event_type"], "Pass:1")
        self.assertEqual(row["shot_count"], 1)
        self.assertEqual(row["shot_events_with_goal_tag"], 1)
        self.assertEqual(row["goal_tag_count"], 2)
        self.assertEqual(row["goal_tag_by_event_type"], "Save attempt:1;Shot:1")
        self.assertEqual(row["duel_ground_attacking"], 1)
        self.assertEqual(row["duel_air"], 1)
        self.assertEqual(row["duel_count"], 2)
        self.assertEqual(row["_shot_origins"], [[88, 40]])
        self.assertEqual(row["_pass_starts"], [[1, 2]])
        self.assertEqual(row["_pass_ends"], [[3, 4]])

    def test_a_pass_missing_an_accuracy_tag_is_not_silently_accurate(self):
        rows, _season, summary = features.build_features(
            [_participation(6, "started")],
            [_event("Pass", 6, tags=[])],
            TAG_MAP,
        )
        self.assertEqual(rows[0]["pass_attempts"], 1)
        self.assertEqual(rows[0]["accurate_passes"], 0)
        self.assertEqual(rows[0]["inaccurate_passes"], 0)
        self.assertIn("pass_accuracy_tags_not_a_partition", rows[0]["quality_flags"])
        self.assertEqual(summary["pass_partition_failures"], 1)

    def test_duplicate_participation_key_is_rejected(self):
        with self.assertRaises(RuntimeError):
            features.build_features(
                [_participation(1, "started"), _participation(1, "started")],
                [],
                TAG_MAP,
            )


class EnglandFeatureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        matches, players, events = participation.load_inputs()
        participation_rows, _summary = participation.build_rows(matches, players, events)
        tag_map = events_audit.load_tag_name_map(participation.RAW_DIR / "tags2name.csv")
        cls.rows, cls.season, cls.summary = features.build_features(participation_rows, events, tag_map)

    def test_keys_links_and_exposure_classes(self):
        keys = {(row["match_id"], row["team_id"], row["player_id"]) for row in self.rows}
        self.assertEqual(len(self.rows), 13_668)
        self.assertEqual(len(keys), 13_668)
        self.assertEqual(self.summary["duplicate_match_keys"], 0)
        self.assertTrue(all(row["competition_id"] == 364 and row["season_id"] == 181150 for row in self.rows))
        self.assertEqual(self.summary["exposure_counts"]["confirmed_on_pitch"], 10_443)
        self.assertEqual(self.summary["exposure_counts"]["confirmed_unused"], 3_191)
        self.assertEqual(self.summary["exposure_counts"]["uncertain"], 34)
        self.assertEqual(self.summary["confirmed_on_pitch_with_zero_events"], 32)
        self.assertEqual(self.summary["unknown_rows_with_events"], 0)
        self.assertEqual(self.summary["unknown_rows_marked_unused"], 0)
        self.assertTrue(all(row["player_id"] != 0 for row in self.rows))
        self.assertTrue(all(row["minutes_played"] is None for row in self.rows))
        self.assertEqual(self.summary["minutes_played_populated"], 0)
        self.assertNotIn("per_90", self.summary)
        self.assertNotIn("per_90", " ".join(features.MATCH_COLUMNS + features.SEASON_COLUMNS))

    def test_global_events_reconcile_with_phase_1b(self):
        balance = self.summary["event_reconciliation"]
        league = self.summary["league_totals_including_player_zero"]
        self.assertEqual(balance["events_in_file"], 643_150)
        self.assertEqual(balance["events_on_participation_rows"], 595_119)
        self.assertEqual(balance["player_id_zero_events"], 48_031)
        self.assertEqual(balance["orphan_events"], 0)
        self.assertEqual(balance["balance"], 643_150)
        self.assertEqual(league["shots"], 8_451)
        self.assertEqual(league["passes"], 328_657)
        self.assertEqual(league["accurate_passes"], 271_280)
        self.assertEqual(league["inaccurate_passes"], 57_377)
        self.assertEqual(league["duels"], 176_688)
        self.assertEqual(league["duel_subtype_sum"], 176_688)
        self.assertEqual(league["keypass_tags"], 2_283)
        self.assertEqual(league["assist_tags"], 617)
        self.assertEqual(league["goal_tags"], 2_007)
        self.assertEqual(league["shot_events_with_goal_tag"], 914)
        self.assertEqual(league["goal_tag_by_event_type"], "Free Kick:74;Save attempt:1019;Shot:914")
        self.assertEqual(self.summary["player_zero_excluded_from_players"]["shots"], 1)
        self.assertEqual(self.summary["player_zero_excluded_from_players"]["passes"], 6)
        self.assertEqual(self.summary["player_zero_excluded_from_players"]["duels"], 18_115)
        self.assertEqual(self.summary["attributed_keypass_by_event_type"], "Duel:58;Free Kick:467;Others on the ball:2;Pass:1749;Shot:7")
        self.assertEqual(self.summary["attributed_assist_by_event_type"], "Duel:16;Free Kick:76;Others on the ball:4;Pass:517;Shot:4")
        self.assertEqual(self.summary["attributed_goal_tag_by_event_type"], "Free Kick:74;Save attempt:1018;Shot:914")
        self.assertEqual(self.summary["unused_row_event_names"], "Duel:27;Foul:3;Offside:1;Others on the ball:10;Pass:39;Shot:2")

    def test_pass_partition_ratios_and_coordinates(self):
        self.assertEqual(self.summary["pass_partition_failures"], 0)
        self.assertEqual(self.summary["negative_counts"], 0)
        self.assertEqual(self.summary["undefined_accuracy_stored_as_zero"], 0)
        self.assertTrue(
            all(row["accurate_passes"] + row["inaccurate_passes"] == row["pass_attempts"] for row in self.rows)
        )
        self.assertTrue(all(row["pass_accuracy"] is None for row in self.rows if row["pass_attempts"] == 0))
        self.assertTrue(all(row["shot_share_of_events"] is None for row in self.rows if row["event_count"] == 0))
        self.assertEqual(sum(row["shot_origin_count"] for row in self.rows), 8_450)
        self.assertEqual(sum(row["shot_origin_missing"] for row in self.rows), 0)
        self.assertEqual(sum(row["pass_start_count"] for row in self.rows), 328_651)
        self.assertEqual(sum(row["pass_end_count"] for row in self.rows), 328_651)
        self.assertEqual(sum(row["pass_end_missing"] for row in self.rows), 0)
        self.assertEqual(sum(row["duel_air"] for row in self.rows), 34_788)
        self.assertEqual(sum(row["duel_ground_attacking"] for row in self.rows), 49_018)
        self.assertEqual(sum(row["duel_ground_defending"] for row in self.rows), 47_531)
        self.assertEqual(sum(row["duel_ground_loose"] for row in self.rows), 27_236)
        self.assertEqual(sum(row["duel_other_subtype"] for row in self.rows), 0)

    def test_season_totals_equal_confirmed_on_pitch_match_totals(self):
        self.assertEqual(len(self.season), 603)
        self.assertEqual(self.summary["unused_rows_with_events"], 7)
        self.assertEqual(self.summary["unused_row_event_count"], 82)
        self.assertTrue(all(not item["in_provisional_young_forward_cohort"] for item in self.summary["unused_rows_with_events_detail"]))
        on_pitch = [row for row in self.rows if row["exposure_class"] == "confirmed_on_pitch"]
        for field in ("event_count", "shot_count", "pass_attempts", "accurate_passes", "inaccurate_passes", "duel_count", "keypass_tag_count", "assist_tag_count", "goal_tag_count"):
            self.assertEqual(sum(row[field] for row in self.season), sum(row[field] for row in on_pitch), field)
        self.assertEqual(self.summary["confirmed_on_pitch_event_count"], 595_119 - 82)
        self.assertTrue(all(row["pass_accuracy"] is None for row in self.season if row["pass_attempts"] == 0))

    def test_cohort_retains_39_and_matches_the_prior_on_pitch_audit(self):
        cohort = [row for row in self.season if row["in_provisional_young_forward_cohort"]]
        summary = self.summary["cohort_season"]
        self.assertEqual(len(cohort), 39)
        self.assertEqual(summary["players"], 39)
        self.assertEqual(summary["with_confirmed_on_pitch"], 30)
        self.assertEqual(summary["no_on_pitch_exposure"], 9)
        self.assertEqual(summary["on_pitch_events"], 16_375)
        self.assertEqual(summary["on_pitch_passes"], 6_450)
        self.assertEqual(summary["on_pitch_accurate_passes"], 5_027)
        self.assertEqual(summary["on_pitch_duels"], 7_347)
        self.assertEqual(summary["on_pitch_shots"], 587)
        self.assertEqual(summary["on_pitch_assist_tags"], 41)
        self.assertEqual(summary["on_pitch_keypass_tags"], 84)
        self.assertEqual(sum(row["zero_event_confirmed_appearances"] for row in cohort), 2)
        self.assertEqual(sum(row["unknown_participation_rows"] for row in cohort), 2)
        self.assertEqual(sum(row["unknown_participation_rows"] > 0 for row in cohort), 2)
        self.assertTrue(
            all(row["confirmed_on_pitch_appearances"] > 0 for row in cohort if row["unknown_participation_rows"])
        )
        self.assertTrue(all(row["event_count"] == 0 and row["pass_accuracy"] is None for row in cohort if row["no_on_pitch_exposure"]))
        self.assertEqual(
            summary["confirmed_appearance_counts"],
            [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 2, 3, 4, 4, 6, 6, 7, 8, 9, 11, 12, 13, 14, 15, 21, 21, 23, 28, 29, 30, 31, 32, 33, 35, 38],
        )
        self.assertEqual(summary["players_with_more_than_one_team"], 1)


if __name__ == "__main__":
    unittest.main()
