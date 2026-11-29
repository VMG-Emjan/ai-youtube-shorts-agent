#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


AGENT_ROOT = Path(__file__).resolve().parents[4]
OUTPUT_DIR = AGENT_ROOT / "outputs"
DATA_DIR = AGENT_ROOT / "data"
HISTORY_PATH = DATA_DIR / "publish-history.json"
CURRENT_JOB_PATH = DATA_DIR / "current-job.json"


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, path)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def read_json(path: Path) -> Any:
    return json.loads(read_text(path))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def slugify(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-.")
    return value[:80] or "video"


def resolve_video(raw: str) -> Path:
    path = Path(raw.strip().strip('"').strip("'")).expanduser().resolve()
    if path.is_dir():
        path = path / "output.mp4"
    if not path.is_file():
        raise FileNotFoundError(f"MP4 bulunamadı: {path}")
    if path.suffix.lower() != ".mp4":
        raise ValueError(f"Yalnız MP4 kabul edilir: {path}")
    return path


def add_issue(issues: list[dict[str, Any]], level: str, code: str, message: str, evidence: Any = None) -> None:
    issue: dict[str, Any] = {"level": level, "code": code, "message": message}
    if evidence is not None:
        issue["evidence"] = evidence
    issues.append(issue)


def run_ffprobe(video: Path) -> dict[str, Any]:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe PATH içinde bulunamadı.")
    command = [
        ffprobe,
        "-v", "error",
        "-show_entries",
        "format=duration,size,bit_rate:stream=index,codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels,pix_fmt",
        "-of", "json",
        str(video),
    ]
    completed = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    if completed.returncode != 0:
        raise RuntimeError(f"ffprobe başarısız: {completed.stderr.strip()}")
    return json.loads(completed.stdout)


def parse_float(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def segment_loudness(video: Path, clips: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not clips:
        return []
    offset = 0.0
    measurements: list[dict[str, Any]] = []
    for index, clip in enumerate(clips, start=1):
        duration = parse_float(clip.get("duration"))
        if duration is None or duration <= 0:
            continue
        command = [
            ffmpeg, "-hide_banner", "-nostats", "-ss", f"{offset:.3f}", "-t", f"{duration:.3f}",
            "-i", str(video), "-vn", "-af", "loudnorm=I=-14:TP=-2:LRA=11:print_format=json",
            "-f", "null", "-",
        ]
        completed = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
        matches = re.findall(r"\{\s*\"input_i\".*?\}", completed.stderr, flags=re.DOTALL)
        measured = None
        if matches:
            try:
                measured = parse_float(json.loads(matches[-1]).get("input_i"))
            except json.JSONDecodeError:
                measured = None
        measurements.append({
            "scene": index,
            "rank": clip.get("rank"),
            "caption": clip.get("caption"),
            "start_seconds": round(offset, 3),
            "duration_seconds": round(duration, 3),
            "integrated_lufs": measured,
        })
        offset += duration
    return measurements


def generate_contact_sheet(video: Path, duration: float, output: Path) -> bool:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or duration <= 0:
        return False
    fps = 6.0 / duration
    command = [
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(video),
        "-vf", f"fps={fps:.8f},scale=270:-1,tile=3x2:padding=8:margin=8",
        "-frames:v", "1", str(output),
    ]
    completed = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    return completed.returncode == 0 and output.is_file()


def visible_ass_payload(line: str) -> str | None:
    if not line.startswith("Dialogue:"):
        return None
    parts = line.rstrip("\r\n").split(",", 9)
    if len(parts) < 10:
        return None
    return re.sub(r"\{[^}]*\}", "", parts[9]).strip()


def audit_companions(folder: Path, issues: list[dict[str, Any]]) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    paths = {
        "build": folder / "build.json",
        "attribution": folder / "attribution.txt",
        "captions": folder / "captions_top.ass",
        "edit_score": folder / "edit_score.md",
    }
    summary: dict[str, Any] = {key: {"path": str(path), "exists": path.is_file()} for key, path in paths.items()}

    build = None
    if not paths["build"].is_file():
        add_issue(issues, "BLOCK", "BUILD_JSON_MISSING", "build.json bulunamadı.", str(paths["build"]))
    else:
        try:
            build = read_json(paths["build"])
        except (OSError, json.JSONDecodeError) as exc:
            add_issue(issues, "BLOCK", "BUILD_JSON_INVALID", "build.json okunamadı.", str(exc))

    clips: list[dict[str, Any]] = []
    declared = None
    if isinstance(build, dict):
        clips = build.get("clips") if isinstance(build.get("clips"), list) else []
        title = str(build.get("title") or "")
        title_match = re.search(r"\bTOP\s*(\d+)\b", title, flags=re.IGNORECASE)
        title_count = int(title_match.group(1)) if title_match else None
        slots = build.get("list_slots")
        try:
            slot_count = int(slots) if slots is not None else None
        except (TypeError, ValueError):
            slot_count = None
        declared = slot_count or title_count
        summary["build_summary"] = {
            "title": title,
            "declared_slots": declared,
            "clip_count": len(clips),
            "ranks_in_clip_order": [clip.get("rank") for clip in clips],
            "duration": build.get("duration"),
            "music": build.get("music"),
        }
        if slot_count and title_count and slot_count != title_count:
            add_issue(issues, "BLOCK", "DECLARED_COUNT_CONFLICT", "Başlık ve list_slots farklı sayılar vaat ediyor.", {"title": title_count, "list_slots": slot_count})
        if declared:
            ranks = []
            for clip in clips:
                try:
                    ranks.append(int(clip.get("rank")))
                except (TypeError, ValueError):
                    pass
            expected_set = set(range(1, declared + 1))
            missing = sorted(expected_set - set(ranks))
            extra = sorted(set(ranks) - expected_set)
            if len(clips) != declared:
                add_issue(issues, "BLOCK", "CLIP_COUNT_MISMATCH", f"Video {declared} öğe vaat ediyor fakat build.json içinde {len(clips)} klip var.", {"declared": declared, "actual": len(clips)})
            if missing or extra or len(set(ranks)) != len(ranks):
                add_issue(issues, "BLOCK", "RANK_SET_INVALID", "Rank kümesi 1..N tam ve benzersiz değil.", {"expected": sorted(expected_set), "actual": ranks, "missing": missing, "extra": extra})
            expected_order = list(range(declared, 0, -1))
            if ranks != expected_order:
                add_issue(issues, "BLOCK", "COUNTDOWN_ORDER_INVALID", "Countdown klip sırası N'den 1'e ilerlemiyor.", {"expected": expected_order, "actual": ranks})

    attribution_text = ""
    if not paths["attribution"].is_file():
        add_issue(issues, "BLOCK", "ATTRIBUTION_MISSING", "attribution.txt bulunamadı.", str(paths["attribution"]))
    else:
        attribution_text = read_text(paths["attribution"])
        scene_lines = [line.strip() for line in attribution_text.splitlines() if line.strip().lower().startswith("scene ")]
        summary["attribution"]["scene_lines"] = scene_lines
        unknown = [line for line in scene_lines if re.search(r"source\s+unknown|unknown\s+source|vault id[^\]]*no", line, flags=re.IGNORECASE)]
        missing_url = [line for line in scene_lines if not re.search(r"https?://", line, flags=re.IGNORECASE)]
        if unknown:
            add_issue(issues, "BLOCK", "UNKNOWN_SOURCE", "Bir veya daha fazla klibin kaynağı bilinmiyor.", unknown)
        if clips and len(scene_lines) < len(clips):
            add_issue(issues, "BLOCK", "ATTRIBUTION_COUNT_MISMATCH", "Her klip için ayrı atıf satırı yok.", {"clips": len(clips), "scene_lines": len(scene_lines)})
        if missing_url:
            add_issue(issues, "BLOCK", "SOURCE_URL_MISSING", "Bir veya daha fazla klip için doğrulanabilir kaynak URL'si yok.", missing_url)
        license_terms = re.compile(r"\b(CC0|CC\s*BY|licensed|license|permission|own footage|original footage)\b", flags=re.IGNORECASE)
        no_license = [line for line in scene_lines if not license_terms.search(line)]
        if no_license:
            add_issue(issues, "WARN", "LICENSE_LABEL_MISSING", "Atıf satırlarında lisans/izin türü açıkça yazmıyor.", no_license)

    if isinstance(build, dict) and build.get("music"):
        if not re.search(r"^\s*music\s*:", attribution_text, flags=re.IGNORECASE | re.MULTILINE):
            add_issue(issues, "BLOCK", "MUSIC_ATTRIBUTION_MISSING", "Kullanılan müzik için kaynak/lisans satırı yok.", build.get("music"))

    if not paths["captions"].is_file():
        add_issue(issues, "WARN", "CAPTIONS_ASS_MISSING", "captions_top.ass bulunamadı; gömülü liste metni doğrulanamadı.", str(paths["captions"]))
    elif declared:
        payloads = [payload for payload in (visible_ass_payload(line) for line in read_text(paths["captions"]).splitlines()) if payload]
        missing_reveals = []
        for rank in range(1, declared + 1):
            prefix = f"{rank}."
            matching = [payload for payload in payloads if payload.startswith(prefix)]
            if not any(payload[len(prefix):].strip() for payload in matching):
                missing_reveals.append(rank)
        if missing_reveals:
            add_issue(issues, "BLOCK", "CAPTION_REVEAL_MISSING", "Bir veya daha fazla rank etiketi video boyunca boş kalıyor.", missing_reveals)

    if not paths["edit_score"].is_file():
        add_issue(issues, "BLOCK", "EDIT_SCORE_MISSING", "edit_score.md bulunamadı; kalite kapısı doğrulanamadı.", str(paths["edit_score"]))
    else:
        score_text = read_text(paths["edit_score"])
        normalized_score_text = score_text.replace(",", ".")
        scores = [parse_float(match) for match in re.findall(r"Puan:\s*([0-9]+(?:\.[0-9]+)?)", normalized_score_text)]
        scores = [score for score in scores if score is not None]
        average_match = re.search(r"Ortalama:\s*([0-9]+(?:\.[0-9]+)?)", normalized_score_text)
        average = parse_float(average_match.group(1)) if average_match else None
        summary["edit_score"].update({"scores": scores, "average": average})
        if len(scores) != 4 or average is None:
            add_issue(issues, "BLOCK", "EDIT_SCORE_INCOMPLETE", "Dört eksenli kalite formu tamamlanmamış.", {"scores": scores, "average": average})
        elif any(score < 1 or score > 10 for score in scores) or average < 1 or average > 10:
            add_issue(issues, "BLOCK", "EDIT_SCORE_RANGE_INVALID", "Kalite puanlarının ve ortalamanın 1-10 aralığında olması gerekir.", {"scores": scores, "average": average})
        elif abs((sum(scores) / len(scores)) - average) > 0.05:
            add_issue(issues, "BLOCK", "EDIT_AVERAGE_MISMATCH", "Yazılı ortalama dört eksen puanının aritmetik ortalamasıyla uyuşmuyor.", {"scores": scores, "average": average, "computed_average": round(sum(scores) / len(scores), 2)})
        elif any(score < 7 for score in scores):
            add_issue(issues, "BLOCK", "EDIT_AXIS_BELOW_GATE", "Kalite formundaki en az bir eksen 7'nin altında.", scores)
        elif average < 7:
            add_issue(issues, "BLOCK", "EDIT_SCORE_BELOW_GATE", "Ortalama edit skoru 7'nin altında.", average)

    return build, summary


def load_history() -> tuple[dict[str, Any], str | None]:
    empty_history = {"schema_version": 1, "items": []}
    if not HISTORY_PATH.is_file():
        return empty_history, f"Yayın geçmişi bulunamadı: {HISTORY_PATH}"
    try:
        history = read_json(HISTORY_PATH)
    except (OSError, json.JSONDecodeError) as exc:
        return empty_history, f"Yayın geçmişi okunamadı: {exc}"
    if not isinstance(history, dict) or not isinstance(history.get("items"), list):
        return empty_history, "Yayın geçmişi beklenen nesne/items dizisi yapısında değil."
    for index, item in enumerate(history["items"]):
        if not isinstance(item, dict):
            return empty_history, f"Yayın geçmişindeki {index}. kayıt nesne değil."
        sha256 = str(item.get("sha256") or "").upper()
        if not re.fullmatch(r"[0-9A-F]{64}", sha256):
            return empty_history, f"Yayın geçmişindeki {index}. kayıtta geçerli SHA-256 yok."
    return history, None


def write_markdown(report: dict[str, Any], path: Path) -> None:
    lines = [
        "# YouTube Shorts Ön Kontrol Raporu",
        "",
        f"- Durum: **{report['status']}**",
        f"- Video: `{report['video_path']}`",
        f"- SHA-256: `{report['sha256']}`",
        f"- Oluşturulma: {report['created_at']}",
        "",
        "## Teknik",
        "",
        f"- Boyut: {report['technical'].get('width')} × {report['technical'].get('height')}",
        f"- Süre: {report['technical'].get('duration_seconds')} saniye",
        f"- Video/Ses: {report['technical'].get('video_codec')} / {report['technical'].get('audio_codec')}",
        "",
        "## Bulgular",
        "",
    ]
    if not report["issues"]:
        lines.append("- Bulgular temiz.")
    else:
        for issue in report["issues"]:
            lines.append(f"- **{issue['level']} — {issue['code']}**: {issue['message']}")
            if "evidence" in issue:
                lines.append(f"  - Kanıt: `{json.dumps(issue['evidence'], ensure_ascii=False)}`")
    if report.get("contact_sheet_path"):
        lines.extend(["", "## Görsel temas sayfası", "", f"`{report['contact_sheet_path']}`"])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Yerel MP4 ve companion dosyaları için YouTube Shorts ön kontrolü.")
    parser.add_argument("video", help="MP4 dosyası veya output.mp4 içeren klasör")
    parser.add_argument("--write-current-job", action="store_true", help="Son raporu data/current-job.json olarak kaydet")
    args = parser.parse_args()

    try:
        video = resolve_video(args.video)
        sha256 = sha256_file(video)
        probe = run_ffprobe(video)
    except Exception as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 1

    issues: list[dict[str, Any]] = []
    streams = probe.get("streams") if isinstance(probe.get("streams"), list) else []
    video_stream = next((stream for stream in streams if stream.get("codec_type") == "video"), {})
    audio_stream = next((stream for stream in streams if stream.get("codec_type") == "audio"), {})
    format_info = probe.get("format") if isinstance(probe.get("format"), dict) else {}
    duration = parse_float(format_info.get("duration")) or 0.0
    width = int(video_stream.get("width") or 0)
    height = int(video_stream.get("height") or 0)

    if not video_stream:
        add_issue(issues, "BLOCK", "VIDEO_STREAM_MISSING", "MP4 içinde video stream'i yok.")
    if duration <= 0 or duration > 180:
        add_issue(issues, "BLOCK", "SHORTS_DURATION_INVALID", "Shorts süresi 0-180 saniye aralığında olmalı.", duration)
    if width <= 0 or height <= 0 or width > height:
        add_issue(issues, "BLOCK", "SHORTS_ORIENTATION_INVALID", "Video kare veya dikey değil.", {"width": width, "height": height})
    if width < 720 or height < 1280:
        add_issue(issues, "WARN", "LOW_OUTPUT_RESOLUTION", "Çıktı çözünürlüğü 720×1280 altı.", {"width": width, "height": height})
    if not audio_stream:
        add_issue(issues, "WARN", "AUDIO_STREAM_MISSING", "MP4 içinde ses stream'i yok.")

    build, companions = audit_companions(video.parent, issues)
    clips = build.get("clips") if isinstance(build, dict) and isinstance(build.get("clips"), list) else []
    loudness = segment_loudness(video, clips)
    valid_loudness = [item["integrated_lufs"] for item in loudness if item.get("integrated_lufs") is not None]
    if len(valid_loudness) >= 2:
        spread = max(valid_loudness) - min(valid_loudness)
        if spread > 4.0:
            add_issue(issues, "WARN", "SCENE_LOUDNESS_SPREAD", "Sahneler arası ses seviyesi farkı 4 LU'dan fazla.", {"spread_lu": round(spread, 2), "scenes": loudness})

    history, history_error = load_history()
    if history_error:
        add_issue(
            issues,
            "BLOCK",
            "PUBLISH_HISTORY_INVALID",
            "Mükerrer yayın koruması doğrulanamadı; yayın geçmişini onarmadan yükleme yapma.",
            history_error,
        )
    duplicate = [item for item in history.get("items", []) if str(item.get("sha256", "")).upper() == sha256]
    if duplicate:
        add_issue(issues, "BLOCK", "DUPLICATE_PUBLISH", "Aynı video SHA-256 ile daha önce yayın geçmişine kaydedilmiş.", duplicate)

    status = "BLOCK" if any(issue["level"] == "BLOCK" for issue in issues) else "WARN" if any(issue["level"] == "WARN" for issue in issues) else "PASS"
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    stem = f"{stamp}_{slugify(video.parent.name)}_{sha256[:8]}"
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    json_path = OUTPUT_DIR / f"{stem}_preflight.json"
    markdown_path = OUTPUT_DIR / f"{stem}_preflight.md"
    contact_path = OUTPUT_DIR / f"{stem}_contact-sheet.jpg"
    contact_created = generate_contact_sheet(video, duration, contact_path)

    report: dict[str, Any] = {
        "schema_version": 1,
        "created_at": now_iso(),
        "status": status,
        "video_path": str(video),
        "video_folder": str(video.parent),
        "sha256": sha256,
        "technical": {
            "width": width,
            "height": height,
            "duration_seconds": round(duration, 3),
            "size_bytes": int(format_info.get("size") or 0),
            "bit_rate": int(format_info.get("bit_rate") or 0),
            "video_codec": video_stream.get("codec_name"),
            "pixel_format": video_stream.get("pix_fmt"),
            "frame_rate": video_stream.get("r_frame_rate"),
            "audio_codec": audio_stream.get("codec_name"),
            "sample_rate": audio_stream.get("sample_rate"),
            "channels": audio_stream.get("channels"),
        },
        "companions": companions,
        "scene_loudness": loudness,
        "issues": issues,
        "contact_sheet_path": str(contact_path) if contact_created else None,
        "report_json_path": str(json_path),
        "report_markdown_path": str(markdown_path),
        "next_action": "Bulguları raporla; SKILL.md içindeki durma koşullarını uygula. Eksik yan kayıtlar için ek onay istemeden kullanıcının yükleme/yayınlama talebi kapsamında devam et." if status == "BLOCK" else "Metadata ve gizli Studio yükleme akışına geç.",
    }
    atomic_write_json(json_path, report)
    write_markdown(report, markdown_path)
    if args.write_current_job:
        atomic_write_json(CURRENT_JOB_PATH, report)

    print(f"DURUM: {status}")
    print(f"VIDEO: {video}")
    print(f"SHA256: {sha256}")
    print(f"RAPOR: {markdown_path}")
    for issue in issues:
        print(f"[{issue['level']}] {issue['code']}: {issue['message']}")
    return 4 if status == "BLOCK" else 2 if status == "WARN" else 0


if __name__ == "__main__":
    raise SystemExit(main())
