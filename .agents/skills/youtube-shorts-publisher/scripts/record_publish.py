#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


AGENT_ROOT = Path(__file__).resolve().parents[4]
DATA_DIR = AGENT_ROOT / "data"
CURRENT_JOB_PATH = DATA_DIR / "current-job.json"
HISTORY_PATH = DATA_DIR / "publish-history.json"


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def atomic_write(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Doğrulanmış YouTube yayınını yerel geçmişe kaydeder.")
    parser.add_argument("--url", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--visibility", choices=["public", "unlisted", "private"], required=True)
    parser.add_argument("--video-id")
    parser.add_argument("--job", type=Path, default=CURRENT_JOB_PATH)
    parser.add_argument("--history", type=Path, default=HISTORY_PATH)
    args = parser.parse_args()

    if not args.job.is_file():
        raise SystemExit(f"İş kaydı bulunamadı: {args.job}")
    job = read_json(args.job)
    sha256 = str(job.get("sha256") or "").upper()
    if not sha256:
        raise SystemExit("current-job içinde SHA-256 yok.")

    if args.history.is_file():
        history = read_json(args.history)
    else:
        history = {"schema_version": 1, "items": []}
    items = history.setdefault("items", [])
    existing = next((item for item in items if str(item.get("sha256", "")).upper() == sha256), None)
    record = {
        "sha256": sha256,
        "video_path": job.get("video_path"),
        "url": args.url,
        "video_id": args.video_id,
        "title": args.title,
        "visibility": args.visibility,
        "published_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    if existing:
        existing.update(record)
    else:
        items.append(record)
    atomic_write(args.history, history)
    print(f"Yayın geçmişi güncellendi: {args.url}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
