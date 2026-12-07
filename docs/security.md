# Security

[← Back to README](../README.md)

## Security

- No passwords, cookies, OAuth keys or API keys are stored in this folder.
- The video is always uploaded as private first.
- Unknown sources, a missing countdown or an empty quality form are reported explicitly.
- `data/publish-history.json` is the duplicate-upload guard; if it is missing or corrupted, the upload stops.
- The final `Yayınla` (Publish) click is never made without user approval.
