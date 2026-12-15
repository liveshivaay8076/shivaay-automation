# Shivaay Automation — feature map

## Production workflow
1. Project workspace: create, search, reopen, delete, and JSON-backup projects.
2. Story Studio: capture premise, genre, script, and narration.
3. Character Bible: retain appearance, wardrobe, voice, role, and continuity notes.
4. Scene & Prompt Studio: split scripts into editable scenes, time each scene, and author visual/negative prompts.
5. Asset Library: upload, list, open, and delete local project assets (100 MB per file limit).
6. Voice Studio: preview text with voices installed in the current browser/device. Voice output is not saved as an audio file.
7. Video Export: browser-side WebM slide render. It is a text/scene-card renderer, not character animation or AI video generation.
8. Exports: download JSON project backups, SRT subtitle timing, and a Markdown prompt pack.

## Local-first and cost model
- No paid API key or cloud account is required for included features.
- Project records and uploaded files are stored on the machine running the Python API.
- Browser voice availability and WebM recording depend on the user's browser/device.
- MP4 encoding can be performed with FFmpeg after export; a full image-to-video animation engine is not bundled.

## Security and operational notes
- API binds to loopback in the provided start script.
- Uploads are limited to 100 MB and stored under a validated project identifier.
- Do not expose the development API directly to the public internet. Add authentication, TLS, rate limiting, and managed storage before multi-user hosting.
