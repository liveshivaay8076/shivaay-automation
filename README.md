# Shivaay Automation — Master Studio v1.1

Free, open-source, local-first Hindi story-to-video production workspace.

## Stack
- Frontend: React + Vite + HTML/CSS/JavaScript
- Local backend: Python 3.10+ + FastAPI
- Storage: local JSON database and local media folder
- Voice preview: browser SpeechSynthesis (voices depend on the device)
- Video export: browser Canvas + MediaRecorder (WebM; codec support depends on browser)

Java is intentionally not part of the web core: Python is the local service/API and browser JavaScript is the UI/rendering layer. A native Android wrapper is a separate deliverable.

## Run
Backend: create a Python virtual environment, install `backend/requirements.txt`, then run `uvicorn app:app --reload --host 127.0.0.1 --port 8000` from the backend folder.

Frontend: run `npm install && npm run dev` from the frontend folder.

## Included features
- Project creation, search, edit, delete, and backend autosave
- JSON backup export/import
- Story idea and script editor with offline template-based draft generation
- Character continuity bible
- Script-to-scene breakdown; editable scene duration, action, visual and negative prompts; scene reordering
- Local asset upload/list/open/delete API (100 MB upload limit)
- Browser voice preview and narration text export (not audio-file synthesis)
- Browser Canvas/MediaRecorder scene-card slideshow export to WebM
- SRT subtitle timing and Markdown prompt-pack export
- Python health endpoint and GitHub Actions backend checks
- No paid API keys or subscription required for included features

## Honest limitations
This is a local production workspace, not an unlimited generative AI model. It does not generate images, animate characters, create lip-sync, or render cinematic video. Prompt generation is local/template-based. Speech uses voices installed in the browser/OS. WebM export is a simple scene-card slideshow, not an image-based animated video. MP4 conversion can be performed separately with FFmpeg. Full generative image/video production requires local models and compatible hardware; it is not included in this release.

## Privacy and security
Projects and uploaded assets are stored on the machine running the Python backend. The starter API is intended for loopback/local use. Do not expose it publicly without authentication, TLS, rate limiting, and security hardening.

## Verification
Backend syntax compilation and included unit tests pass in the development workspace. Frontend dependency installation/build could not be verified in this environment because npm installation timed out. Run `npm install && npm run build` before production deployment.

## License
MIT
