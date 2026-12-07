<div align="center">

<img src="docs/assets/logo.svg" alt="Short Agent logo" width="120">

# Short Agent

**Check a YouTube Short on your PC, then publish it only with your approval.**

A Codex Desktop agent package that checks a local MP4 file, prepares YouTube Shorts metadata and performs an approval-gated upload in an open YouTube Studio session.<br />
Uploads start as private, and the final Publish click is never made without you.

[![Python](https://img.shields.io/badge/scripts-Python-3776ab?style=flat-square&logo=python&logoColor=white)](.agents/skills/youtube-shorts-publisher/scripts/)
[![Tests](https://img.shields.io/badge/tests-8%20passing-2ea44f?style=flat-square)](tests/)
[![Approval gated](https://img.shields.io/badge/publish-approval%20gated-f4c430?style=flat-square)](docs/security.md)

<sub>**English** · [Türkçe sürüm (Releases)](https://github.com/VMG-Emjan/ai-youtube-shorts-agent/releases/tag/turkce)</sub>

<a href="#get-started"><img alt="Get started" src="https://img.shields.io/badge/Get%20started-4493F8?style=for-the-badge" height="40"></a> <a href="docs/security.md"><img alt="Security" src="https://img.shields.io/badge/Security-24292f?style=for-the-badge" height="40"></a> <a href="docs/checked-files.md"><img alt="Checked files" src="https://img.shields.io/badge/Checked%20files-24292f?style=for-the-badge" height="40"></a>

<br />

<img src="docs/assets/hero.svg" alt="An output.mp4 is dropped on BASLAT or DENETLE, the preflight checks the video and its companion files, the Codex agent fills metadata and uploads privately in YouTube Studio, and the final publish waits for your approval." width="1000" />

<sub>Local checks first, a private upload second, your approval last.</sub>

<img src="docs/assets/readme/screen-preflight.jpg" alt="Preflight output with status BLOCK: build.json, attribution.txt and edit_score.md are missing and the publish history is not valid." width="1000" />

<sub>Real output of <code>preflight.py</code> on a 6-second color-bar test video made with ffmpeg: without companion files and publish history it blocks the upload. Nothing was uploaded.</sub>

</div>

## What Short Agent does

> 🇹🇷 **Türkçe sürüm:** Bu projenin Türkçe belgeli hâli [Releases → Türkçe sürüm](https://github.com/VMG-Emjan/ai-youtube-shorts-agent/releases/tag/turkce) altında. *(A Turkish-language edition is available under Releases.)*

You finish a Short, drop the MP4 on a launcher, and the agent does the routine part: it checks the file and its
companion files, prepares the metadata, uploads the video as private in your open YouTube Studio session and waits for YouTube's checks.

| Feature | What it means for you |
|---|---|
| Drag-and-drop launcher | `BASLAT.cmd` runs the check and opens a Codex task in this folder |
| Check-only mode | `DENETLE.cmd` writes a JSON/Markdown report without opening Codex |
| Companion file checks | `build.json`, `attribution.txt`, `captions_top.ass`, `edit_score.md` |
| Duplicate guard | `data/publish-history.json` stops a second upload of the same video |
| Private first | Every upload starts private |
| Approval gate | Before the final `Yayınla` (Publish) click the agent names the video and channel and waits for your yes; otherwise it stays private |

## Get started

1. Drop `output.mp4` on `BASLAT.cmd` (or double-click it and enter the path).
2. In the Codex task that opens, type `başlat` and press **Send**.
3. When the agent asks before the final publish, confirm it yourself (without a yes the video stays private).

Only want the check? Drop the MP4 on `DENETLE.cmd`. Details: [Usage](docs/usage.md) · [Check only](docs/check-only.md).

## Showcases

### 1. Pre-check a video

<img src="docs/assets/readme/preflight.svg" alt="Card: what the preflight checks and how it reports." width="800" />

<img src="docs/assets/readme/screen-preflight.jpg" alt="Preflight output: status BLOCK with four blockers and one warning." width="800" />

<sub>Real output of <code>preflight.py</code> on a generated color-bar MP4 with no companion files.</sub>

### 2. Trust the safety rules

<img src="docs/assets/readme/tests.svg" alt="Card: the two test files and what the scripts guarantee." width="800" />

<img src="docs/assets/readme/screen-tests.jpg" alt="pytest output: 8 passed." width="800" />

<sub>Real output of <code>python -m pytest -q</code> in the repository.</sub>

## How it works

The launchers call `scripts/prepare_job.ps1`, which runs the preflight in `.agents/skills/youtube-shorts-publisher/scripts/`.
The Codex skill in `.agents/skills/youtube-shorts-publisher/` then drives YouTube Studio, and `record_publish.py` records a verified publish in the local history.

## Quality

- `python -m pytest -q`: 8 passed (run while making this README).
- The upload and publish steps were not run here: they need a real YouTube Studio session.

## Known limitations

- Windows only (`.cmd` launchers, PowerShell) and needs the Codex Desktop app.
- Upload works through an open YouTube Studio session, not the YouTube API.
- Without companion files and a publish history, the preflight blocks the upload by design.

## Documentation

| Page | What is in it |
|---|---|
| [Usage](docs/usage.md) | Launcher steps |
| [Check only](docs/check-only.md) | Report without opening Codex |
| [Checked files](docs/checked-files.md) | Companion files the preflight looks for |
| [Security](docs/security.md) | What is never stored and never done automatically |
