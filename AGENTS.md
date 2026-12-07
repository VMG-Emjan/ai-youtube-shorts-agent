# Short Agent working instructions

- Speak Turkish with the user.
- For any request to audit, prepare metadata for, upload or publish a YouTube Short, use the `$youtube-shorts-publisher` skill and read its `SKILL.md` file in full.
- Do not assume a fixed video folder or a `testNNN` path. Use the path the user gives, or the absolute path in `data/current-job.json`.
- Read and write all local text files as UTF-8.
- First inspect the actual MP4 and its companion files; do not guess about sources, clip count, ordering, quality or AI usage.
- Always prepare every external upload as a private draft first.
- The user's explicit upload/publish request authorizes the private upload; after reporting source/quality uncertainties, do not additionally ask for risk acceptance. The final `Yayınla` (Publish) click ALWAYS needs the user's confirmation at that moment: state which video goes public on which channel and wait for a clear yes. A request to only audit/prepare is NOT authorization to upload or publish.
- Do not ask for, copy or store the user's password, cookies, OAuth keys, API keys or Chrome profile.
- If a video with the same SHA-256 has already been published, stop the second upload and show the history record.
- If `data/publish-history.json` is missing or invalid, duplicate-publish protection cannot be verified; block the upload.
- Even if the YouTube checks come back clean, do not treat unknown sources as having verified rights.
- Do not consider the job complete until the URL and public visibility have been verified after publishing.

## Getting started

When the user gives `başlat` ("start"), `seçili videoyu hazırla` ("prepare the selected video") or a similar instruction:

1. Read the `data/current-job.json` file.
2. If there is no record, ask for an absolute MP4 or folder path.
3. If the path in the record no longer exists, do not run a broad disk scan; ask for a new absolute path or tell the user to drag the video onto `BASLAT.cmd` again.
4. Run the skill's preflight check.
5. Report the findings to the user; then run the Studio flow within the approval limits.
