from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".agents" / "skills" / "youtube-shorts-publisher" / "scripts" / "record_publish.py"


class RecordPublishTests(unittest.TestCase):
    def test_record_is_created_and_updated_by_sha(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            job = folder / "job.json"
            history = folder / "history.json"
            job.write_text(json.dumps({"sha256": "ABC123", "video_path": "C:/video.mp4"}), encoding="utf-8")
            command = [
                sys.executable,
                str(SCRIPT),
                "--url", "https://youtube.com/shorts/example",
                "--title", "Example",
                "--visibility", "public",
                "--job", str(job),
                "--history", str(history),
            ]
            first = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(0, first.returncode, first.stderr)
            second = subprocess.run(command + ["--video-id", "example"], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(0, second.returncode, second.stderr)
            payload = json.loads(history.read_text(encoding="utf-8"))
            self.assertEqual(1, len(payload["items"]))
            self.assertEqual("example", payload["items"][0]["video_id"])


if __name__ == "__main__":
    unittest.main()
