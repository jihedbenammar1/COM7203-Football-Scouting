"""Phase 2B participation tests.

Synthetic cases are labelled and do not come from the Wyscout files.
The England test rebuilds the table from the local match and event files.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import build_player_participation as participation  # noqa: E402


def _person(player_id, red="0"):
    return {
        "playerId": player_id,
        "goals": "0",
        "ownGoals": "0",
        "redCards": red,
        "yellowCards": "0",
    }


def _block(lineup, bench, substitutions, team_id=10):
    return {
        "teamId": team_id,
        "side": "home",
        "formation": {
            "lineup": [_person(player_id) for player_id in lineup],
            "bench": [_person(player_id) for player_id in bench],
            "substitutions": substitutions,
        },
    }


class SyntheticParticipationTest(unittest.TestCase):
    def test_unused_substitute_requires_a_real_substitution_list(self):
        classified, source = participation.classify_team_match(
            _block([1], [2], [{"playerIn": 3, "playerOut": 1, "minute": 70},])
        )
        # player 3 is not on the bench: contradictory, and player 2 was never used.
        by_id = {row["player_id"]: row for row in classified}
        self.assertEqual(by_id[1]["participation_status"], "started")
        self.assertEqual(by_id[1]["observed_substitution_exit_minute"], 70)
        self.assertIsNone(by_id[1]["observed_entry_minute"])
        self.assertEqual(by_id[2]["participation_status"], "unused_substitute")
        self.assertTrue(by_id[2]["unused_substitute"])
        self.assertEqual(by_id[2]["participation_certainty"], "confirmed_unused")
        self.assertEqual(source["substitution_list_status"], "list")

    def test_string_null_substitution_list_is_unknown_not_unused(self):
        classified, source = participation.classify_team_match(_block([1], [2], "null"))
        by_id = {row["player_id"]: row for row in classified}
        self.assertEqual(source["substitution_list_status"], "string_null")
        self.assertEqual(by_id[1]["participation_status"], "started")
        self.assertEqual(by_id[1]["participation_certainty"], "confirmed_on_pitch")
        self.assertIn("exit_unknown_because_substitution_list_null", by_id[1]["flags"])
        self.assertEqual(by_id[2]["participation_status"], "unknown_bench")
        self.assertFalse(by_id[2]["unused_substitute"])
        self.assertEqual(by_id[2]["participation_certainty"], "uncertain")

    def test_chain_records_entry_and_exit_without_inventing_minutes_played(self):
        classified, source = participation.classify_team_match(
            _block(
                [1],
                [2, 3],
                [
                    {"playerIn": 2, "playerOut": 1, "minute": 60},
                    {"playerIn": 3, "playerOut": 2, "minute": 80},
                ],
            )
        )
        by_id = {row["player_id"]: row for row in classified}
        self.assertEqual(source["chained_player_ids"], 1)
        self.assertEqual(by_id[2]["participation_status"], "substitute_on")
        self.assertEqual(by_id[2]["observed_entry_minute"], 60)
        self.assertEqual(by_id[2]["observed_substitution_exit_minute"], 80)
        self.assertIn("chained_substitution", by_id[2]["flags"])
        self.assertEqual(by_id[3]["observed_entry_minute"], 80)
        self.assertIsNone(by_id[3]["observed_substitution_exit_minute"])
        self.assertIsNone(by_id[1]["minutes_played"] if "minutes_played" in by_id[1] else None)

    def test_red_card_field_is_not_an_exit_minute(self):
        block = _block([1], [2], [])
        block["formation"]["lineup"][0]["redCards"] = "70"
        classified, _source = participation.classify_team_match(block)
        starter = next(row for row in classified if row["player_id"] == 1)
        self.assertEqual(starter["observed_red_card_field"], 70)
        self.assertIsNone(starter["observed_substitution_exit_minute"])
        self.assertIn("red_card_not_subbed_off", starter["flags"])
        self.assertEqual(starter["participation_status"], "started")

    def test_substitution_after_90_is_kept_and_flagged(self):
        classified, source = participation.classify_team_match(
            _block([1], [2], [{"playerIn": 2, "playerOut": 1, "minute": 93}])
        )
        self.assertEqual(source["substitution_rows_minute_over_90"], 1)
        coming_on = next(row for row in classified if row["player_id"] == 2)
        self.assertEqual(coming_on["observed_entry_minute"], 93)
        self.assertIn("substitution_after_minute_90", coming_on["flags"])
        self.assertEqual(coming_on["participation_status"], "substitute_on")

    def test_zero_events_do_not_cancel_a_confirmed_appearance(self):
        match = {
            "wyId": 1,
            "competitionId": 364,
            "seasonId": 181150,
            "dateutc": "2017-08-11 18:45:00",
            "teamsData": {"10": _block([1], [2], [])},
        }
        rows, summary = participation.build_rows([match], {}, [])
        starter = next(row for row in rows if row["player_id"] == 1)
        self.assertEqual(starter["event_count"], 0)
        self.assertTrue(starter["on_pitch_with_zero_events"])
        self.assertEqual(starter["participation_status"], "started")
        self.assertIsNone(starter["minutes_played"])
        self.assertEqual(summary["minutes_played_populated"], 0)
        self.assertNotIn("per_90", summary)

    def test_classification_is_deterministic(self):
        block = _block([1], [2, 3], [{"playerIn": 2, "playerOut": 1, "minute": 55}])
        first, _source = participation.classify_team_match(block)
        second, _source = participation.classify_team_match(block)
        self.assertEqual(
            [(row["player_id"], row["participation_status"]) for row in first],
            [(row["player_id"], row["participation_status"]) for row in second],
        )


class EnglandParticipationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        matches, players, events = participation.load_inputs()
        cls.rows, cls.summary = participation.build_rows(matches, players, events)

    def test_table_identity_and_referential_scope(self):
        summary = self.summary
        self.assertEqual(summary["rows"], 13_668)
        self.assertEqual(summary["duplicate_keys"], 0)
        self.assertEqual(summary["unique_match_team_player_keys"], 13_668)
        self.assertEqual(summary["matches"], 380)
        self.assertEqual(summary["competition_ids"], {"364": 13_668})
        self.assertEqual(summary["season_ids"], {"181150": 13_668})
        self.assertEqual(summary["source_totals"]["lineup_memberships"], 8_360)
        self.assertEqual(summary["source_totals"]["bench_memberships"], 5_308)
        self.assertEqual(
            summary["status_counts"]["started"]
            + summary["status_counts"]["substitute_on"]
            + summary["status_counts"]["unused_substitute"]
            + summary["status_counts"]["unknown_bench"],
            13_668,
        )

    def test_known_metadata_anomalies_are_preserved(self):
        source = self.summary["source_totals"]
        self.assertEqual(source["substitution_rows"], 2_083)
        self.assertEqual(source["substitution_rows_minute_over_90"], 56)
        self.assertEqual(len(self.summary["substitution_list_null_team_matches"]), 5)
        self.assertEqual(len(self.summary["chained_substitution_team_matches"]), 3)
        self.assertEqual(source["chained_players"], 3)
        self.assertEqual(self.summary["flag_counts"]["red_card_not_subbed_off"], 37)
        self.assertEqual(self.summary["flag_counts"]["red_card_field_on_bench_row"], 2)
        self.assertEqual(self.summary["flag_counts"]["missing_player_record"], 5)
        self.assertEqual(self.summary["flag_counts"]["substitution_after_minute_90"], 112)
        self.assertEqual(self.summary["unknown_bench_rows"], 34)
        self.assertEqual(self.summary["status_counts"]["unused_substitute"], 3_191)

    def test_events_reconcile_without_using_them_to_define_participation(self):
        events = self.summary["event_reconciliation"]
        self.assertEqual(events["events_in_file"], 643_150)
        self.assertEqual(events["player_id_zero_events_excluded"], 48_031)
        self.assertEqual(events["orphan_events"], 0)
        self.assertEqual(events["balance"], 643_150)
        self.assertEqual(self.summary["confirmed_on_pitch_with_zero_events"], 32)
        self.assertTrue(
            all(
                row["participation_status"] == "substitute_on"
                for row in self.rows
                if row["on_pitch_with_zero_events"]
            )
        )

    def test_young_forward_cohort_matches_the_seasonal_audit(self):
        cohort = self.summary["provisional_young_forward_cohort"]
        self.assertEqual(cohort["players"], 39)
        self.assertEqual(cohort["players_with_a_confirmed_on_pitch_row"], 30)
        self.assertEqual(cohort["players_unused_substitute_only"], 9)
        self.assertEqual(cohort["players_not_resolved_to_those_two"], [])
        self.assertEqual(cohort["players_with_at_least_one_event"], 30)
        self.assertEqual(cohort["on_pitch_players_with_no_events"], [])
        self.assertEqual(cohort["unused_only_players_with_an_event"], [])
        self.assertEqual(cohort["rows"], 597)
        self.assertEqual(cohort["on_pitch_rows_with_zero_events"], 2)
        self.assertEqual(cohort["unknown_bench_rows"], 2)
        self.assertEqual(cohort["players_with_an_unknown_bench_row"], 2)
        self.assertEqual(len(cohort["unknown_bench_players_also_confirmed_on_pitch"]), 2)

    def test_no_minutes_played_or_per_90_values(self):
        self.assertEqual(self.summary["minutes_played_populated"], 0)
        self.assertTrue(all(row["minutes_played"] is None for row in self.rows))
        self.assertNotIn("per_90", self.summary)
        joined = " ".join(participation.COLUMNS)
        self.assertNotIn("per_90", joined)


if __name__ == "__main__":
    unittest.main()
