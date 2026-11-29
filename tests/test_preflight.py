from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".agents" / "skills" / "youtube-shorts-publisher" / "scripts" / "preflight.py"
SPEC = importlib.util.spec_from_file_location("short_preflight", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class CompanionAuditTests(unittest.TestCase):
    def write(self, folder: Path, name: str, content: str) -> None:
        (folder / name).write_text(content, encoding="utf-8")

    def test_incomplete_countdown_and_unknown_sources_block(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            build = {
                "title": "TOP 5 SLEEPY OWLS",
                "list_slots": 5,
                "music": "music_bed.m4a",
                "clips": [{"rank": rank, "duration": 1} for rank in (2, 4, 5, 3)],
            }
            self.write(folder, "build.json", json.dumps(build))
            self.write(folder, "attribution.txt", "\n".join(f"Scene {i}: Owl [source unknown]" for i in range(1, 5)))
            self.write(folder, "captions_top.ass", "Dialogue: 0,0,1,List,,,,,,{\\b1}1.{\\b0}\n")
            self.write(folder, "edit_score.md", "Puan:\nPuan:\nPuan:\nPuan:\n## Ortalama:\n")
            issues: list[dict] = []
            MODULE.audit_companions(folder, issues)
            codes = {issue["code"] for issue in issues if issue["level"] == "BLOCK"}
            self.assertIn("CLIP_COUNT_MISMATCH", codes)
            self.assertIn("RANK_SET_INVALID", codes)
            self.assertIn("COUNTDOWN_ORDER_INVALID", codes)
            self.assertIn("UNKNOWN_SOURCE", codes)
            self.assertIn("MUSIC_ATTRIBUTION_MISSING", codes)
            self.assertIn("CAPTION_REVEAL_MISSING", codes)
            self.assertIn("EDIT_SCORE_INCOMPLETE", codes)

    def test_complete_two_item_countdown_passes_companion_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            build = {
                "title": "TOP 2 OWLS",
                "list_slots": 2,
                "clips": [
                    {"rank": 2, "duration": 1, "caption": "Second"},
                    {"rank": 1, "duration": 1, "caption": "Winner"},
                ],
            }
            self.write(folder, "build.json", json.dumps(build))
            self.write(
                folder,
                "attribution.txt",
                "Scene 1: https://example.com/1 [CC BY]\nScene 2: https://example.com/2 [CC BY]\n",
            )
            self.write(
                folder,
                "captions_top.ass",
                "Dialogue: 0,0,1,List,,,,,,{\\b1}2. Second{\\b0}\n"
                "Dialogue: 0,0,1,List,,,,,,{\\b1}1. Winner{\\b0}\n",
            )
            self.write(
                folder,
                "edit_score.md",
                "Puan: 8\nPuan: 8\nPuan: 8\nPuan: 8\n## Ortalama: 8\n",
            )
            issues: list[dict] = []
            MODULE.audit_companions(folder, issues)
            blockers = [issue for issue in issues if issue["level"] == "BLOCK"]
            self.assertEqual([], blockers)

    def test_single_edit_axis_below_gate_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            build = {
                "title": "TOP 2 OWLS",
                "list_slots": 2,
                "clips": [
                    {"rank": 2, "duration": 1, "caption": "Second"},
                    {"rank": 1, "duration": 1, "caption": "Winner"},
                ],
            }
            self.write(folder, "build.json", json.dumps(build))
            self.write(
                folder,
                "attribution.txt",
                "Scene 1: https://example.com/1 [CC BY]\nScene 2: https://example.com/2 [CC BY]\n",
            )
            self.write(
                folder,
                "captions_top.ass",
                "Dialogue: 0,0,1,List,,,,,,{\\b1}2. Second{\\b0}\n"
                "Dialogue: 0,0,1,List,,,,,,{\\b1}1. Winner{\\b0}\n",
            )
            self.write(
                folder,
                "edit_score.md",
                "Puan: 6\nPuan: 10\nPuan: 10\nPuan: 10\n## Ortalama: 9\n",
            )
            issues: list[dict] = []
            MODULE.audit_companions(folder, issues)
            codes = {issue["code"] for issue in issues if issue["level"] == "BLOCK"}
            self.assertIn("EDIT_AXIS_BELOW_GATE", codes)

    def test_invalid_publish_history_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            history_path = Path(temp) / "publish-history.json"
            self.write(history_path.parent, history_path.name, "{invalid json")
            original_history_path = MODULE.HISTORY_PATH
            MODULE.HISTORY_PATH = history_path
            try:
                history, error = MODULE.load_history()
            finally:
                MODULE.HISTORY_PATH = original_history_path

            self.assertEqual([], history["items"])
            self.assertIsNotNone(error)
            self.assertIn("Yayın geçmişi okunamadı", error)

    def test_missing_publish_history_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            missing_path = Path(temp) / "publish-history.json"
            original_history_path = MODULE.HISTORY_PATH
            MODULE.HISTORY_PATH = missing_path
            try:
                history, error = MODULE.load_history()
            finally:
                MODULE.HISTORY_PATH = original_history_path

            self.assertEqual([], history["items"])
            self.assertIsNotNone(error)
            self.assertIn("Yayın geçmişi bulunamadı", error)

    def test_non_object_publish_history_item_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            history_path = Path(temp) / "publish-history.json"
            self.write(history_path.parent, history_path.name, json.dumps({"schema_version": 1, "items": [None]}))
            original_history_path = MODULE.HISTORY_PATH
            MODULE.HISTORY_PATH = history_path
            try:
                history, error = MODULE.load_history()
            finally:
                MODULE.HISTORY_PATH = original_history_path

            self.assertEqual([], history["items"])
            self.assertIsNotNone(error)
            self.assertIn("kayıt nesne değil", error)

    def test_edit_score_out_of_range_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            build = {
                "title": "TOP 2 OWLS",
                "list_slots": 2,
                "clips": [
                    {"rank": 2, "duration": 1, "caption": "Second"},
                    {"rank": 1, "duration": 1, "caption": "Winner"},
                ],
            }
            self.write(folder, "build.json", json.dumps(build))
            self.write(
                folder,
                "attribution.txt",
                "Scene 1: https://example.com/1 [CC BY]\nScene 2: https://example.com/2 [CC BY]\n",
            )
            self.write(
                folder,
                "captions_top.ass",
                "Dialogue: 0,0,1,List,,,,,,{\\b1}2. Second{\\b0}\n"
                "Dialogue: 0,0,1,List,,,,,,{\\b1}1. Winner{\\b0}\n",
            )
            self.write(
                folder,
                "edit_score.md",
                "Puan: 70\nPuan: 8\nPuan: 8\nPuan: 8\n## Ortalama: 8\n",
            )
            issues: list[dict] = []
            MODULE.audit_companions(folder, issues)
            codes = {issue["code"] for issue in issues if issue["level"] == "BLOCK"}
            self.assertIn("EDIT_SCORE_RANGE_INVALID", codes)


if __name__ == "__main__":
    unittest.main()
