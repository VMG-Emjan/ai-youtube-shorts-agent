---
name: youtube-shorts-publisher
description: Used to audit a local MP4 file and the production records next to it, prepare English metadata for YouTube Shorts, and run the upload and the user-requested publishing flow in an open YouTube Studio session. Not used for editing video or for assuming source rights.
---

# YouTube Shorts Publisher

This skill runs when the user wants to audit, upload, prepare metadata for, or publish a Short video.

## Input resolution

1. The MP4 or folder path the user gives is always the primary source.
2. If no explicit path is given, read `data/current-job.json` in the project root.
3. The path may change; do not hard-code assumptions about the video root, the `testNNN` name or the drive layout.
4. In the folder containing the MP4, look for the `build.json`, `attribution.txt`, `captions_top.ass` and `edit_score.md` files.
5. If the path in `current-job.json` no longer exists, do not run a broad disk scan. Ask the user for a new absolute MP4/folder path, or tell them to drag the MP4 onto `BASLAT.cmd` again.
6. Numbered files such as `1.mp4`, `2.mp4` in the `output mp4` folder are valid single inputs. If companion files are missing, do not treat that as an application start-up error; report it in the preflight as named source/quality blocks.

## Mandatory preflight

Run from the project root:

```powershell
python .agents/skills/youtube-shorts-publisher/scripts/preflight.py "<MP4-veya-klasör-yolu>" --write-current-job
```

Read the JSON and Markdown report. Do not hide `BLOCK` findings from the user.

- If the source or music rights are unknown, do not treat them as cleared by YouTube's copyright check.
- If the list count promised in the title, the actual clip/rank set, or the final reveal is missing, the content promise is wrong.
- If the quality form is empty, the human quality gate has not been passed.
- If the same SHA-256 has already been published, do not accidentally upload it a second time.
- If `data/publish-history.json` is missing, corrupt or has an unexpected structure, duplicate-publish protection cannot be verified; do not silently treat the file as empty, and block the upload.

The user's explicit upload/publish request authorizes the private upload; do not additionally ask for risk acceptance. The final public release ALWAYS needs a point-of-action confirmation from the user (step 5). Report missing production, attribution, caption and quality records and the uncertainties they cause; continue with the requested flow without waiting for extra approval for these. Do not present the report's BLOCK status or unverified rights/quality status as if it had passed. A duplicate video, invalid publish history, wrong channel, file mismatch, and YouTube copyright/policy issues are reasons to stop. A request to only audit/prepare is NOT authorization to publish.

## Metadata

Before generating metadata, actually examine the video, the report and the contact sheet. For detailed decisions, read the [YouTube policy notes](references/youtube-policy.md).

- The title and first description lines must be in English, natural, and match the video exactly.
- Do not promise any number, animal, event, reaction or final reveal that is not in the video.
- Do not use unverified credit or ownership claims in the description.
- Use at most 3-4 relevant hashtags and roughly 6-12 narrowly scoped tags; do not keyword-stuff.
- Your Channel defaults: language English, category `Pets & Animals`, general audience and not made for kids. Still verify each video's content individually.

## YouTube Studio flow

When browser actions are needed, use the existing Chrome/YouTube Studio session and read the browser-control skill appropriate for that session in full. Do not copy cookies, passwords, OAuth keys or the Chrome profile.

1. Verify from the visible interface that the channel is the correct `Your Channel` and that its channel ID is `UCxxxxxxxxxxxxxxxxxxxxxx`.
2. Upload the video as private first.
3. Fill in the title, description, audience, language, category, limited tags and any required content disclosures.
4. Wait for the YouTube checks to finish and report the result to the user.
5. When the user wants a public release, state which video will be published on which channel and ask for confirmation; click `Yayınla` (Publish) only after a clear yes. If only an upload was requested, or the user does not confirm, leave it private.
6. After publishing, verify the video URL, visibility and title from the public page.
7. After verification, update the local history:

```powershell
python .agents/skills/youtube-shorts-publisher/scripts/record_publish.py --url "<video-url>" --title "<başlık>" --visibility public
```

For interface details and stop conditions, read the [Studio workflow](references/studio-workflow.md).
