# Usage

[← Back to README](../README.md)

## Usage

### Easiest method

1. Drag the `output.mp4` file you want to publish and drop it onto the `BASLAT.cmd` file.
2. A pre-check report is prepared and Codex Desktop opens in this folder.
3. Open a new task in Codex and type `başlat` ("start"). The starter text is also copied to the clipboard, so you can simply press `Ctrl+V`.
4. The agent uploads the video as private, fills in the metadata and waits for YouTube's checks.
5. Before the final public release, it tells you which video goes public on which channel and asks for your
   confirmation; it clicks `Yayınla` (Publish) only after a clear yes. If you only asked for an upload, or do not
   confirm, the video stays private.

If you double-click `BASLAT.cmd`, it asks for the path to the MP4 or the video folder. You can drag in the current file for each new video; directories are not fixed, and companion files are looked up next to the selected MP4. If the previous job path no longer exists, the agent does not scan the whole disk; it asks for the new absolute path.

The launcher does not use the `codex app` command from npm. It invokes the registered `codex:` protocol of the installed Windows app to open a new task in the agent folder and pass in the job text; therefore it does not redirect to the Microsoft Store install page.

When the app opens, the task text is ready. To start, just press the **Send** button; the launcher never gives the final **Publish** approval on YouTube automatically.
