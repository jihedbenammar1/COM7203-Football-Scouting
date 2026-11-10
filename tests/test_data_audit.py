"""Locks for the Phase 1A Wyscout metadata audit.

The tests recompute checks from the local files. They do not store a sample
of players and they do not parse event JSON. England event records are locked
in ``test_england_events.py``.
"""

from __future__ import annotations

import json
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import audit_wyscout as audit  # noqa: E402


class DataAuditTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit.build_report()

    def test_manifest_checksums_match_retrieved_files(self):
        manifest = json.loads(
            (ROOT / "data" / "provenance" / "wyscout_figshare_manifest.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertGreaterEqual(len(manifest["files_retrieved"]), 6)
        for item in manifest["files_retrieved"]:
            path = ROOT / item["local_path"]
            self.assertTrue(path.is_file(), item["local_path"])
            self.assertEqual(path.stat().st_size, item["size_bytes"])
            self.assertEqual(audit.sha256_file(path), item["sha256"])
            self.assertEqual(audit.md5_file(path), item["figshare_computed_md5"])

    def test_match_zip_members_match_the_manifest(self):
        manifest = json.loads(
            (ROOT / "data" / "provenance" / "wyscout_figshare_manifest.json").read_text(
                encoding="utf-8"
            )
        )
        matches = next(item for item in manifest["files_retrieved"] if item["file_name"] == "matches.zip")
        _parsed, members = audit.load_matches_zip(ROOT / matches["local_path"])
        found = {member["name"]: member for member in members}
        self.assertEqual(set(found), {item["name"] for item in matches["zip_members"]})
        for item in matches["zip_members"]:
            self.assertEqual(found[item["name"]]["sha256"], item["sha256"])
            self.assertEqual(found[item["name"]]["uncompressed_bytes"], item["uncompressed_bytes"])

    def test_completed_years_on_the_proposed_reference_date(self):
        ref = date(2017, 8, 1)
        self.assertEqual(audit.completed_years(date(1999, 8, 1), ref), 18)
        self.assertEqual(audit.completed_years(date(1999, 8, 2), ref), 17)
        self.assertEqual(audit.completed_years(date(1994, 8, 1), ref), 23)
        self.assertEqual(audit.completed_years(date(1993, 8, 2), ref), 23)
        self.assertEqual(audit.completed_years(date(1993, 8, 1), ref), 24)

    def test_england_file_is_one_season_of_competition_364(self):
        england = self.report["england_competition"]
        self.assertEqual(england["name"], "English first division")
        self.assertEqual(england["wyId"], 364)
        matches = self.report["england_matches"]
        self.assertEqual(matches["records"], 380)
        self.assertEqual(matches["distinct_teams"], 20)
        file_row = next(
            row for row in self.report["match_files"] if row["file"] == "matches_England.json"
        )
        self.assertEqual(file_row["season_ids"], {"181150": 380})
        self.assertEqual(file_row["duration"], {"Regular": 380})
        self.assertEqual(file_row["dates_utc"]["min"], "2017-08-11 18:45:00")

    def test_match_ids_are_unique_across_the_zip(self):
        parsed, _members = audit.load_matches_zip(audit.RAW_DIR / "matches.zip")
        ids = [match["wyId"] for rows in parsed.values() for match in rows]
        self.assertEqual(len(ids), 1941)
        self.assertEqual(len(ids), len(set(ids)))

    def test_player_ids_and_roles(self):
        players = self.report["players"]
        self.assertEqual(players["records"], 3603)
        self.assertEqual(players["duplicate_wyId"], [])
        self.assertEqual(players["role_code_mismatch_count"], 0)
        self.assertEqual(players["role_name_counts"]["Forward"], 720)
        self.assertEqual(players["position_like_keys_found"], ["role"])
        self.assertEqual(players["birth_date_unparsed"], 0)

    def test_young_forward_partition_and_no_striker_label(self):
        cohort = self.report["cohort"]
        self.assertEqual(cohort["definition"]["central_striker"], "not calculated; no source field")
        self.assertEqual(
            self.report["england_matches"]["structure"]["position_like_keys_found"],
            [],
        )
        on_reference = cohort["by_date"]["proposed_reference_1_aug_2017"]
        self.assertEqual(on_reference["squad_forwards_aged_18_to_23"], 39)
        parts = (
            on_reference["started_only"]
            + on_reference["substitute_only"]
            + on_reference["both_started_and_came_on"]
            + on_reference["bench_only"]
        )
        self.assertEqual(parts, 39)
        self.assertEqual(on_reference["bench_only"], 9)
        self.assertEqual(cohort["bench_only_reference_forwards_on_null_substitution_team"], 0)
        self.assertEqual(cohort["squad_forwards_with_parsed_birth_date"], 119)

    def test_card_fields_are_not_zero_one_counts(self):
        structure = self.report["england_matches"]["structure"]
        red = structure["lineup_red_card_summary"]
        yellow = structure["lineup_yellow_card_summary"]
        self.assertEqual(red["nonzero_numeric_rows"], 37)
        self.assertGreater(red["nonzero_max"], 1)
        self.assertFalse(red["nonzero_values_include_1"])
        self.assertGreater(yellow["nonzero_max"], 1)
        self.assertEqual(structure["substitution_minute_min"], 3)
        self.assertEqual(structure["substitution_minute_max"], 95)
        self.assertEqual(structure["issue_counts"]["substitutions_string_null"], 5)

    def test_tag_map_mentions_assist_and_not_expected_goals(self):
        tags = self.report["name_maps"]["tags2name.csv"]
        events = self.report["name_maps"]["eventid2name.csv"]
        self.assertIn("assist", tags["second_column"])
        self.assertTrue(tags["text_mentions_assist"])
        self.assertFalse(tags["text_mentions_expected_goals_or_xg"])
        self.assertFalse(events["text_mentions_expected_goals_or_xg"])
        self.assertFalse(tags["text_mentions_market_or_price"])

    def test_events_archive_is_listed_without_parsing_json(self):
        self.assertTrue((audit.RAW_DIR / "events.zip").exists())
        self.assertEqual((audit.RAW_DIR / "events.zip").stat().st_size, 77_323_413)
        self.assertTrue(self.report["events_zip"]["present"])
        members = {
            item["name"]: item["uncompressed_bytes"]
            for item in self.report["events_zip"]["members_listed_without_parsing_json"]
        }
        self.assertEqual(members["events_England.json"], 188_888_614)
        self.assertEqual(len(members), 7)
        self.assertIn("does not parse event JSON", self.report["events_zip"]["note"])


if __name__ == "__main__":
    unittest.main()
