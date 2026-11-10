"""Locks for the Phase 1B England event audit.

``setUpClass`` reruns ``audit_england_events.build_report()`` on the local
files. It does not download, and it does not extract the other leagues.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import audit_england_events as events  # noqa: E402


class EnglandEventsAuditTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = events.build_report()

    def test_archive_integrity(self):
        integrity = self.report["integrity"]
        self.assertEqual(integrity["events_zip_bytes"], 77_323_413)
        self.assertTrue(integrity["events_zip_bytes_match_figshare"])
        self.assertEqual(integrity["events_zip_md5"], "7c20e8647e7eda58d7838a0c7b1ec6ab")
        self.assertTrue(integrity["events_zip_md5_match_figshare"])
        self.assertEqual(
            integrity["events_zip_sha256"],
            "877e015b716ffdeea18f04418e3f24fed307ed03c37ff305cabe1f47c4822a45",
        )
        self.assertEqual(integrity["england_member"], "events_England.json")
        self.assertEqual(integrity["extracted_bytes"], 188_888_614)
        self.assertTrue(integrity["extracted_bytes_match_zip_member"])
        self.assertEqual(
            integrity["extracted_sha256"],
            "301599543aa1a7fa457bb8ef33c9fe860bf81dca65d418d618d68abcda3defad",
        )
        names = [item["name"] for item in integrity["zip_members"]]
        self.assertEqual(
            names,
            [
                "events_England.json",
                "events_European_Championship.json",
                "events_France.json",
                "events_Germany.json",
                "events_Italy.json",
                "events_Spain.json",
                "events_World_Cup.json",
            ],
        )

    def test_record_identity_and_required_fields(self):
        quality = self.report["quality"]
        self.assertEqual(quality["records"], 643_150)
        self.assertEqual(quality["unique_event_ids"], 643_150)
        self.assertEqual(quality["duplicate_event_ids"], 0)
        self.assertEqual(quality["null_event_ids"], 0)
        self.assertEqual(quality["missing_required_key"], {})
        self.assertEqual(
            quality["keys"],
            [
                "eventId",
                "eventName",
                "eventSec",
                "id",
                "matchId",
                "matchPeriod",
                "playerId",
                "positions",
                "subEventId",
                "subEventName",
                "tags",
                "teamId",
            ],
        )
        self.assertEqual(quality["match_period_counts"], {"1H": 323_574, "2H": 319_576})
        self.assertEqual(quality["event_sec_problems"], {})
        self.assertEqual(quality["coordinates_outside_0_to_100"], 0)
        self.assertEqual(quality["coordinates_non_numeric"], 0)
        self.assertEqual(quality["coordinates_missing_xy"], 0)

    def test_published_event_counts_and_pass_partition(self):
        quality = self.report["quality"]
        metrics = quality["metrics_from_published_labels"]
        self.assertEqual(quality["event_name_counts"]["Pass"], 328_657)
        self.assertEqual(quality["event_name_counts"]["Shot"], 8_451)
        self.assertEqual(quality["event_name_counts"]["Duel"], 176_688)
        self.assertEqual(metrics["accurate_pass"], 271_280)
        self.assertEqual(metrics["not_accurate_pass"], 57_377)
        self.assertEqual(metrics["accurate_pass"] + metrics["not_accurate_pass"], metrics["pass"])
        self.assertEqual(quality["passes_with_both_accuracy_tags"], 0)
        self.assertEqual(quality["passes_with_neither_accuracy_tag"], 0)
        self.assertEqual(quality["event_name_disagrees_with_name_map"], 0)
        self.assertEqual(quality["event_pair_not_in_name_map"], 1_558)
        self.assertEqual(quality["empty_subtype_by_event_name"], {"Offside": 1_558})
        self.assertEqual(quality["unknown_tag_ids"], {})

    def test_match_player_and_team_links(self):
        links = self.report["quality"]["links"]
        self.assertEqual(links["england_matches"], 380)
        self.assertEqual(links["england_matches_with_events"], 380)
        self.assertEqual(links["england_matches_without_events"], [])
        self.assertEqual(links["event_match_ids_not_in_england_file"], {})
        self.assertEqual(links["team_id_not_in_teams_file"], 0)
        self.assertEqual(links["team_id_not_in_that_match"], 0)
        self.assertEqual(links["player_id_not_in_players_file"], {"0": 48_031})
        self.assertEqual(links["player_id_not_in_that_match_squad"], 48_031)

    def test_young_forward_cohort_on_pitch_versus_bench(self):
        cohort = self.report["young_forward_cohort"]
        self.assertEqual(cohort["all"]["players"], 39)
        self.assertEqual(cohort["on_pitch_from_squad_lists"]["players"], 30)
        self.assertEqual(cohort["on_pitch_from_squad_lists"]["players_with_at_least_one_event"], 30)
        self.assertEqual(cohort["bench_only"]["players"], 9)
        self.assertEqual(cohort["bench_only"]["players_with_at_least_one_event"], 0)
        self.assertEqual(cohort["bench_only"]["players_with_no_events"], 9)
        self.assertEqual(cohort["all"]["event_totals"]["events"], 16_375)
        self.assertEqual(cohort["all"]["event_totals"]["shots"], 587)
        self.assertEqual(cohort["bench_only"]["event_totals"], {})

    def test_goal_and_card_tags_are_not_collapsed(self):
        quality = self.report["quality"]
        self.assertEqual(quality["goal_tag_by_event_name"]["Shot"], 914)
        self.assertEqual(quality["goal_tag_by_event_name"]["Save attempt"], 1_019)
        self.assertEqual(quality["metrics_from_published_labels"]["goal_tag"], 2_007)
        self.assertEqual(quality["metrics_from_published_labels"]["assist_tag"], 617)
        coverage = quality["card_tag_vs_lineup_field"]["stored_red_coverage"]
        self.assertEqual(coverage["stored_nonzero_rows"], 39)
        self.assertEqual(coverage["stored_with_red_tag"], 22)
        self.assertEqual(coverage["stored_with_second_yellow_tag_and_not_red_tag"], 17)
        self.assertEqual(coverage["stored_with_neither_tag"], 0)

    def test_rates_and_expected_goals_are_not_calculated(self):
        self.assertEqual(
            self.report["metric_rules"]["not_calculated"],
            ["expected goals", "market value", "minutes per 90", "exact minutes played"],
        )
        self.assertNotIn("per_90", self.report["quality"])
        halves = self.report["quality"]["half_length_from_event_sec"]
        self.assertEqual(halves["other_periods"], [])
        self.assertEqual(halves["1H"]["match_periods"], 380)
        self.assertLess(halves["1H"]["whistle_event_sec_median"], 45 * 60)


if __name__ == "__main__":
    unittest.main()
