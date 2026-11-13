"""Phase 3A exploratory tests.

Synthetic cases are labelled and do not come from the Wyscout files.
The England test rebuilds the cohort description from the local files.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import audit_england_events as events_audit  # noqa: E402
import build_player_features as features  # noqa: E402
import build_player_participation as participation  # noqa: E402
import exploratory_analysis as explore  # noqa: E402

TAG_MAP = {101: "Goal", 301: "assist", 302: "keyPass", 1801: "accurate", 1802: "not accurate"}


def _participation(player_id, status, match_id=1, team_id=10, cohort=True):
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
        "positions": positions if positions is not None else [{"x": 80, "y": 40}, {"x": 90, "y": 50}],
    }


class SyntheticExplorationTest(unittest.TestCase):
    def test_rank_correlation_and_median_are_descriptive(self):
        self.assertAlmostEqual(explore.spearman([1, 2, 3, 4], [1, 2, 3, 4]), 1)
        self.assertAlmostEqual(explore.spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1)
        self.assertIsNone(explore.spearman([1, 1, 1], [1, 2, 3]))
        self.assertEqual(explore.display_text("S. Mouni\\u00e9"), "S. Mounié")
        self.assertEqual(explore.median([1, 3, 2]), 2)
        self.assertEqual(explore.median([1, 2, 3, 4]), 2.5)

    def test_unused_events_and_zero_denominators_stay_out_of_the_played_profile(self):
        # Synthetic: player 1 played, player 2 is an unused substitute with a shot, player 3 has no pass.
        participation_rows = [
            _participation(1, "started", match_id=1),
            _participation(2, "unused_substitute", match_id=1),
            _participation(3, "started", match_id=2),
        ]
        events = [
            _event("Pass", 1, tags=[1801], match_id=1),
            _event("Shot", 1, match_id=1, positions=[{"x": 88, "y": 40}]),
            _event("Shot", 2, match_id=1, positions=[{"x": 90, "y": 10}]),
            _event("Duel", 3, match_id=2, subtype="Air duel"),
        ]
        match_rows, season_rows, _summary = features.build_features(participation_rows, events, TAG_MAP)
        players = {1: {"shortName": "A. One"}, 3: {"shortName": "C. Three"}}
        analysis = explore.build_analysis(match_rows, season_rows, players)
        self.assertEqual(analysis["cohort_players"], 3)
        self.assertEqual(analysis["on_pitch_shots"], 1)
        self.assertEqual(analysis["shot_origin_count_on_pitch_cohort"], 1)
        self.assertEqual(analysis["shot_origins"], [[88, 40]])
        self.assertEqual(analysis["players_with_undefined_pass_accuracy"], 2)
        self.assertTrue(all(row["pass_accuracy"] is None or row["passes"] > 0 for row in analysis["played_for_plots"]))
        full = analysis["sensitivity"][0]
        played = next(row for row in analysis["sensitivity"] if row["minimum_confirmed_appearances"] == 1)
        self.assertEqual(full["players_included"], 3)
        self.assertEqual(played["players_included"], 2)
        self.assertEqual(played["players_excluded"], 1)
        self.assertIsNone(next(row["pass_accuracy"] for row in season_rows if row["player_id"] == 3))
        self.assertNotIn("per_90", explore.SUMMARY_PATH.name)
        self.assertTrue(all("per_90" not in row["label"] for row in analysis["sensitivity"]))

    def test_a_synthetic_unused_event_is_quarantined_not_reclassified(self):
        match = {
            "wyId": 1,
            "label": "Home - Away, 0 - 0",
            "dateutc": "2017-08-12 15:00:00",
            "teamsData": {
                "10": {
                    "teamId": 10,
                    "side": "home",
                    "formation": {
                        "lineup": [{"playerId": 1, "goals": "0", "ownGoals": "0", "redCards": "0", "yellowCards": "0"}],
                        "bench": [{"playerId": 2, "goals": "0", "ownGoals": "0", "redCards": "0", "yellowCards": "0"}],
                        "substitutions": [{"playerIn": 3, "playerOut": 1, "minute": 70}],
                    },
                },
                "11": {
                    "teamId": 11,
                    "side": "away",
                    "formation": {
                        "lineup": [{"playerId": 4, "goals": "0", "ownGoals": "0", "redCards": "0", "yellowCards": "0"}],
                        "bench": [],
                        "substitutions": [],
                    },
                },
            },
        }
        event = _event("Foul", 2, subtype="Out of game foul", positions=[{"x": 50, "y": 50}])
        rows, _summary = participation.build_rows([match], {2: {"shortName": "A. Bench", "role": {"name": "Forward"}, "birthDate": "1998-01-01"}}, [event])
        bench = next(row for row in rows if row["player_id"] == 2)
        self.assertEqual(bench["participation_status"], "unused_substitute")
        conflicts = explore.investigate_conflicts(
            [match],
            {2: {"shortName": "A. Bench", "role": {"name": "Forward"}, "birthDate": "1998-01-01"}},
            [event],
            rows,
            {10: {"name": "Home"}, 11: {"name": "Away"}},
        )
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0]["pattern"], "single_out_of_game_foul")
        self.assertEqual(conflicts[0]["recommended_treatment"], "retain_and_quarantine")
        self.assertFalse(conflicts[0]["reclassified"])
        self.assertEqual(bench["participation_status"], "unused_substitute")


class EnglandExplorationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        matches, players, events = participation.load_inputs()
        teams = {
            row["wyId"]: row
            for row in __import__("json").loads((participation.RAW_DIR / "teams.json").read_text(encoding="utf-8"))
        }
        rows, _summary = participation.build_rows(matches, players, events)
        tag_map = events_audit.load_tag_name_map(participation.RAW_DIR / "tags2name.csv")
        match_rows, season_rows, feature_summary = features.build_features(rows, events, tag_map)
        cls.analysis = explore.build_analysis(match_rows, season_rows, players)
        cls.conflicts = explore.investigate_conflicts(matches, players, events, rows, teams)
        cls.feature_summary = feature_summary
        cls.rows = rows

    def test_regenerated_totals_match_the_audits(self):
        balance = self.feature_summary["event_reconciliation"]
        self.assertEqual(balance["balance"], 643_150)
        self.assertEqual(self.analysis["cohort_players"], 39)
        self.assertEqual(self.analysis["players_with_confirmed_appearance"], 30)
        self.assertEqual(self.analysis["players_without_confirmed_appearance"], 9)
        self.assertEqual(self.analysis["on_pitch_events"], 16_375)
        self.assertEqual(self.analysis["on_pitch_shots"], 587)
        self.assertEqual(self.analysis["on_pitch_passes"], 6_450)
        self.assertEqual(self.analysis["on_pitch_accurate_passes"], 5_027)
        self.assertEqual(self.analysis["on_pitch_duels"], 7_347)
        self.assertEqual(self.analysis["shot_origin_count_on_pitch_cohort"], 587)
        self.assertTrue(self.analysis["orientation_supports_attacking_x100"])
        self.assertGreater(self.analysis["shot_origin_x_median_all_player_rows"], 50)

    def test_unused_event_conflicts_are_retained_and_not_reclassified(self):
        self.assertEqual(len(self.conflicts), 7)
        self.assertEqual(sum(row["event_count"] for row in self.conflicts), 82)
        self.assertTrue(all(row["recommended_treatment"] == "retain_and_quarantine" for row in self.conflicts))
        self.assertTrue(all(row["reclassified"] is False for row in self.conflicts))
        self.assertTrue(all(row["participation_status"] == "unused_substitute" for row in self.conflicts))
        self.assertTrue(all(row["in_provisional_young_forward_cohort"] is False for row in self.conflicts))
        by_player = {row["player_id"]: row for row in self.conflicts}
        self.assertEqual(by_player[434159]["pattern"], "single_out_of_game_foul")
        self.assertEqual(by_player[71654]["pattern"], "single_out_of_game_foul")
        self.assertEqual(by_player[8049]["pattern"], "single_other_event")
        self.assertEqual(by_player[8958]["pattern"], "sustained_second_half_sequence")
        self.assertEqual(by_player[3413]["pattern"], "sustained_second_half_sequence")
        self.assertEqual(by_player[3326]["pattern"], "sustained_second_half_sequence")
        self.assertEqual(by_player[25393]["pattern"], "sustained_second_half_sequence")
        self.assertEqual(by_player[8958]["distinct_players_in_second_half_window"], 12)
        self.assertTrue(by_player[8958]["every_recorded_player_in_has_an_event"])
        self.assertTrue(by_player[3413]["every_recorded_player_in_has_an_event"])
        self.assertTrue(by_player[3326]["every_recorded_player_in_has_an_event"])
        self.assertTrue(by_player[25393]["every_recorded_player_in_has_an_event"])
        statuses = {
            (row["match_id"], row["team_id"], row["player_id"]): row["participation_status"]
            for row in self.rows
        }
        for conflict in self.conflicts:
            self.assertEqual(statuses[(conflict["match_id"], conflict["team_id"], conflict["player_id"])], "unused_substitute")

    def test_sensitivity_keeps_the_full_population_and_labels_the_cuts(self):
        table = {row["minimum_confirmed_appearances"]: row for row in self.analysis["sensitivity"]}
        self.assertEqual(table[0]["players_included"], 39)
        self.assertEqual(table[1]["players_included"], 30)
        self.assertLess(table[5]["players_included"], 30)
        self.assertLess(table[15]["players_included"], table[5]["players_included"])
        self.assertEqual(table[0]["players_with_undefined_pass_accuracy"], 10)
        self.assertEqual(sum(row["no_on_pitch_exposure"] for row in self.analysis["players_with_no_on_pitch_pass"]), 9)
        self.assertEqual(sum(row["appearances"] > 0 for row in self.analysis["players_with_no_on_pitch_pass"]), 1)
        self.assertTrue(all(row["label"].startswith("exploratory") for row in self.analysis["sensitivity"]))
        self.assertGreaterEqual(len(self.analysis["exposure_band"]), 1)
        self.assertEqual(
            [row["appearances"] for row in self.analysis["exposure_band"]],
            sorted(row["appearances"] for row in self.analysis["exposure_band"]),
        )

    def test_figures_use_the_calculated_series(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = explore.write_figures(self.analysis, Path(folder))
            self.assertEqual(len(paths), len(explore.FIGURES))
            for path in paths:
                self.assertGreater(path.stat().st_size, 2_000)


if __name__ == "__main__":
    unittest.main()
