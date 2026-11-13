"""Phase 3B profile comparison tests.

Synthetic cases are labelled and do not come from the Wyscout files.
The England test uses the provisional cohort already defined in Phase 2C.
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
import compare_appearance_profiles as profiles  # noqa: E402

TAG_MAP = {101: "Goal", 301: "assist", 302: "keyPass", 1801: "accurate", 1802: "not accurate"}


def _row(player_id, status, match_id, passes, accurate, shots=0, events=None, cohort=True):
    if events is None:
        events = passes + shots
    return {
        "match_id": match_id,
        "team_id": 10,
        "player_id": player_id,
        "participation_status": status,
        "exposure_class": "confirmed_on_pitch" if status in {"started", "substitute_on"} else "confirmed_unused",
        "in_provisional_young_forward_cohort": cohort,
        "event_count": events,
        "shot_count": shots,
        "pass_attempts": passes,
        "accurate_passes": accurate,
        "inaccurate_passes": passes - accurate,
        "duel_count": 0,
    }


def _season(player_id, cohort=True):
    return {"player_id": player_id, "in_provisional_young_forward_cohort": cohort}


class SyntheticProfileTest(unittest.TestCase):
    def test_zero_passes_stay_undefined_and_one_match_is_too_little_evidence(self):
        rows = [
            _row(1, "started", 1, passes=0, accurate=0, shots=1),
            _row(2, "started", 2, passes=4, accurate=4),
        ]
        comparison = profiles.compare_profiles(rows, [_season(1), _season(2)], {})
        by_id = {player["player_id"]: player for player in comparison["players"]}
        self.assertIsNone(by_id[1]["all_confirmed"]["pass_accuracy"])
        self.assertEqual(by_id[1]["all_confirmed_leave_one_out"]["evidence"], "undefined")
        self.assertEqual(by_id[2]["all_confirmed"]["pass_accuracy"], 1.0)
        self.assertEqual(by_id[2]["all_confirmed"]["pass_attempts"], 4)
        self.assertEqual(by_id[2]["all_confirmed"]["appearances"], 1)
        self.assertEqual(by_id[2]["all_confirmed_leave_one_out"]["evidence"], "too_little_evidence")
        self.assertIsNone(by_id[2]["all_confirmed_leave_one_out"]["max_absolute_change"])
        self.assertNotIn("per_90", comparison)

    def test_starts_exclude_substitute_passes_and_one_match_can_move_the_ratio(self):
        # Synthetic: two starts and one substitute appearance.
        rows = [
            _row(5, "started", 1, passes=10, accurate=10),
            _row(5, "started", 2, passes=10, accurate=0),
            _row(5, "substitute_on", 3, passes=10, accurate=10),
        ]
        comparison = profiles.compare_profiles(rows, [_season(5)], {5: {"shortName": "A. Example"}})
        player = comparison["players"][0]
        self.assertEqual(player["confirmed_appearances"], 3)
        self.assertEqual(player["starts"], 2)
        self.assertEqual(player["all_confirmed"]["pass_attempts"], 30)
        self.assertEqual(player["all_confirmed"]["pass_accuracy"], 20 / 30)
        self.assertEqual(player["starts_only"]["pass_attempts"], 20)
        self.assertEqual(player["starts_only"]["pass_accuracy"], 0.5)
        self.assertEqual(player["all_confirmed_leave_one_out"]["evidence"], "single_match_changes_ratio")
        self.assertAlmostEqual(player["all_confirmed_leave_one_out"]["max_absolute_change"], abs(20 / 30 - 1.0))
        self.assertEqual(player["all_confirmed_leave_one_out"]["influential_match"]["removed_pass_attempts"], 10)
        self.assertTrue(player["profiles_differ_by_reporting_label"])

    def test_a_match_with_no_passes_does_not_change_a_defined_ratio(self):
        rows = [
            _row(7, "started", 1, passes=8, accurate=4),
            _row(7, "started", 2, passes=8, accurate=4),
            _row(7, "substitute_on", 3, passes=0, accurate=0, shots=2),
        ]
        check = profiles.leave_one_match_out(rows)
        self.assertEqual(check["pass_accuracy"], 0.5)
        self.assertEqual(check["evidence"], "not_moved_by_one_match_under_the_reporting_label")
        self.assertEqual(check["max_absolute_change"], 0.0)
        self.assertEqual(check["influential_match"]["remaining_pass_attempts"], 16)


class EnglandProfileTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        matches, players, events = participation.load_inputs()
        rows, _summary = participation.build_rows(matches, players, events)
        tag_map = events_audit.load_tag_name_map(participation.RAW_DIR / "tags2name.csv")
        match_rows, season_rows, _feature_summary = features.build_features(rows, events, tag_map)
        cls.comparison = profiles.compare_profiles(match_rows, season_rows, players)

    def test_cohort_and_pass_totals_match_the_confirmed_appearance_audit(self):
        comparison = self.comparison
        self.assertEqual(comparison["cohort_players"], 39)
        self.assertEqual(comparison["players_with_a_confirmed_appearance"], 30)
        pool = comparison["all_confirmed_pool"]
        starts = comparison["starts_only_pool"]
        self.assertEqual(pool["event_count"], 16_375)
        self.assertEqual(pool["pass_attempts"], 6_450)
        self.assertEqual(pool["accurate_passes"], 5_027)
        self.assertEqual(pool["shot_count"], 587)
        self.assertEqual(pool["duel_count"], 7_347)
        self.assertEqual(pool["appearances"], 440)
        self.assertLessEqual(starts["pass_attempts"], pool["pass_attempts"])
        self.assertLessEqual(starts["appearances"], pool["appearances"])
        self.assertEqual(starts["accurate_passes"] + (pool["accurate_passes"] - starts["accurate_passes"]), 5_027)
        self.assertNotIn("per_90", comparison)
        self.assertNotIn("rank", comparison)
        self.assertIn("five-percentage-point reporting threshold", comparison["reporting_label"])
        self.assertIn("does not run a significance test", comparison["reporting_label"])

    def test_every_ratio_carries_its_denominator_and_zero_stays_undefined(self):
        for player in self.comparison["players"]:
            for profile in (player["all_confirmed"], player["starts_only"]):
                self.assertIn("appearances", profile)
                self.assertIn("pass_attempts", profile)
                if profile["pass_attempts"] == 0:
                    self.assertIsNone(profile["pass_accuracy"])
                else:
                    self.assertEqual(
                        profile["pass_accuracy"],
                        profile["accurate_passes"] / profile["pass_attempts"],
                    )
            self.assertGreaterEqual(player["confirmed_appearances"], player["starts"])
            check = player["all_confirmed_leave_one_out"]
            self.assertEqual(check["appearances"], player["confirmed_appearances"])
            self.assertEqual(check["pass_attempts"], player["all_confirmed"]["pass_attempts"])
            if check["evidence"] == "undefined":
                self.assertEqual(check["pass_attempts"], 0)
            if check["evidence"] == "too_little_evidence":
                self.assertLess(check["matches_with_a_pass"], 2)
                self.assertGreater(check["pass_attempts"], 0)
            if check["evidence"] == "single_match_changes_ratio":
                self.assertGreaterEqual(check["matches_with_a_pass"], 2)
                self.assertGreaterEqual(check["max_absolute_change"], profiles.MATERIAL_ABSOLUTE_CHANGE)
            if check["evidence"] == "not_moved_by_one_match_under_the_reporting_label":
                self.assertLess(check["max_absolute_change"], profiles.MATERIAL_ABSOLUTE_CHANGE)

    def test_evidence_labels_cover_the_cohort_without_ranking(self):
        labels = [player["all_confirmed_leave_one_out"]["evidence"] for player in self.comparison["players"]]
        self.assertEqual(len(labels), 39)
        self.assertEqual(sorted(player["player_id"] for player in self.comparison["players"]), [player["player_id"] for player in self.comparison["players"]])
        self.assertEqual(labels.count("undefined"), 10)
        self.assertEqual(labels.count("too_little_evidence"), 4)
        self.assertEqual(labels.count("single_match_changes_ratio"), 5)
        self.assertEqual(labels.count("not_moved_by_one_match_under_the_reporting_label"), 20)

    def test_starts_are_a_subset_and_only_sandro_crosses_the_profile_label(self):
        comparison = self.comparison
        starts = comparison["starts_only_pool"]
        self.assertEqual(starts["appearances"], 220)
        self.assertEqual(starts["event_count"], 12_824)
        self.assertEqual(starts["pass_attempts"], 5_101)
        self.assertEqual(starts["accurate_passes"], 3_996)
        self.assertEqual(starts["shot_count"], 458)
        self.assertEqual(starts["duel_count"], 5_717)
        self.assertEqual(comparison["players_with_a_start"], 22)
        self.assertEqual(comparison["players_only_as_substitute"], 8)
        start_labels = [player["starts_only_leave_one_out"]["evidence"] for player in comparison["players"]]
        self.assertEqual(start_labels.count("undefined"), 17)
        self.assertEqual(start_labels.count("too_little_evidence"), 1)
        self.assertEqual(start_labels.count("single_match_changes_ratio"), 6)
        self.assertEqual(start_labels.count("not_moved_by_one_match_under_the_reporting_label"), 15)
        moved = [
            player["player_id"]
            for player in comparison["players"]
            if player["all_confirmed_leave_one_out"]["evidence"] == "single_match_changes_ratio"
        ]
        self.assertEqual(moved, [5911, 55224, 234408, 270828, 346158])
        thin = [
            player["player_id"]
            for player in comparison["players"]
            if player["all_confirmed_leave_one_out"]["evidence"] == "too_little_evidence"
        ]
        self.assertEqual(thin, [134708, 227756, 448038, 531655])
        differed = [player for player in comparison["players"] if player["profiles_differ_by_reporting_label"]]
        self.assertEqual([player["player_id"] for player in differed], [5911])
        sandro = differed[0]
        self.assertEqual(sandro["confirmed_appearances"], 8)
        self.assertEqual(sandro["starts"], 3)
        self.assertEqual(sandro["all_confirmed"]["accurate_passes"], 60)
        self.assertEqual(sandro["all_confirmed"]["pass_attempts"], 80)
        self.assertEqual(sandro["starts_only"]["accurate_passes"], 30)
        self.assertEqual(sandro["starts_only"]["pass_attempts"], 44)
        for player in comparison["players"]:
            self.assertNotIn("per_90", player)
            self.assertNotIn("rank", player)


if __name__ == "__main__":
    unittest.main()
