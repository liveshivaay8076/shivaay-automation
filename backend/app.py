"""Shivaay Automation local-first API."""
from __future__ import annotations
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, PlainTextResponse
from pathlib import Path
from typing import Any
import json, mimetypes, re, shutil, uuid

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
UPLOADS = ROOT / "uploads"
DATA.mkdir(exist_ok=True)
UPLOADS.mkdir(exist_ok=True)
DB = DATA / "projects.json"
MAX_UPLOAD_BYTES = 100 * 1024 * 1024
SAFE_ID = re.compile(r"^[a-zA-Z0-9_-]{1,100}$")

def read_db() -> list[dict[str, Any]]:
    if not DB.exists():
        DB.write_text("[]", encoding="utf-8")
    try:
        value = json.loads(DB.read_text(encoding="utf-8"))
        return value if isinstance(value, list) else []
    except (OSError, json.JSONDecodeError):
        raise HTTPException(500, "Project database is unreadable; restore a JSON backup.")

def write_db(items: list[dict[str, Any]]) -> None:
    temp = DB.with_suffix(".tmp")
    temp.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(DB)

def safe_project_id(value: str) -> str:
    if not SAFE_ID.fullmatch(value):
        raise HTTPException(400, "Invalid project id")
    return value

def srt_time(seconds: float) -> str:
    ms = max(0, round(seconds * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, milli = divmod(rem, 1000)
    return f"{h:02}:{m:02}:{s:02},{milli:03}"

app = FastAPI(title="Shivaay Automation Local API", version="1.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_credentials=False, allow_methods=["GET", "POST", "DELETE"], allow_headers=["Content-Type"])

@app.get("/api/health")
def health():
    return {"ok": True, "app": "Shivaay Automation", "version": app.version, "storage": "local", "upload_limit_mb": 100}

@app.get("/api/projects")
def list_projects():
    return read_db()

@app.post("/api/projects")
def save_project(project: dict[str, Any]):
    project = dict(project)
    project["id"] = safe_project_id(str(project.get("id") or uuid.uuid4()))
    project.setdefault("title", "Untitled project")
    items = read_db()
    for index, old in enumerate(items):
        if old.get("id") == project["id"]:
            items[index] = project
            write_db(items)
            return project
    items.insert(0, project)
    write_db(items)
    return project

@app.delete("/api/projects/{project_id}")
def delete_project(project_id: str):
    project_id = safe_project_id(project_id)
    items = read_db()
    filtered = [p for p in items if p.get("id") != project_id]
    if len(filtered) == len(items):
        raise HTTPException(404, "Project not found")
    write_db(filtered)
    return {"deleted": project_id}

@app.post("/api/assets")
async def upload_asset(file: UploadFile = File(...), project_id: str = "general"):
    project_id = safe_project_id(project_id)
    safe_name = Path(file.filename or "asset.bin").name.replace(" ", "_")
    if safe_name in {"", ".", ".."}:
        raise HTTPException(400, "Invalid filename")
    folder = UPLOADS / project_id
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"{uuid.uuid4().hex}_{safe_name}"
    size = 0
    try:
        with target.open("wb") as out:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_UPLOAD_BYTES:
                    raise HTTPException(413, "Maximum upload size is 100 MB")
                out.write(chunk)
    except Exception:
        target.unlink(missing_ok=True)
        raise
    finally:
        await file.close()
    return {"id": target.name.split("_", 1)[0], "name": safe_name, "size": size, "type": file.content_type or mimetypes.guess_type(safe_name)[0] or "application/octet-stream", "url": f"/api/assets/{project_id}/{target.name}"}

@app.get("/api/assets/{project_id}")
def list_assets(project_id: str):
    project_id = safe_project_id(project_id)
    folder = UPLOADS / project_id
    if not folder.exists():
        return []
    return [{"name": p.name, "size": p.stat().st_size, "url": f"/api/assets/{project_id}/{p.name}"} for p in sorted(folder.iterdir()) if p.is_file()]

@app.get("/api/assets/{project_id}/{filename}")
def get_asset(project_id: str, filename: str):
    project_id = safe_project_id(project_id)
    clean_name = Path(filename).name
    if clean_name != filename:
        raise HTTPException(400, "Invalid filename")
    target = UPLOADS / project_id / clean_name
    if not target.exists() or not target.is_file():
        raise HTTPException(404, "Asset not found")
    return FileResponse(target)

@app.delete("/api/assets/{project_id}/{filename}")
def delete_asset(project_id: str, filename: str):
    project_id = safe_project_id(project_id)
    clean_name = Path(filename).name
    if clean_name != filename:
        raise HTTPException(400, "Invalid filename")
    target = UPLOADS / project_id / clean_name
    if not target.exists() or not target.is_file():
        raise HTTPException(404, "Asset not found")
    target.unlink()
    return {"deleted": clean_name}

@app.post("/api/export/{project_id}/srt", response_class=PlainTextResponse)
def export_srt(project_id: str):
    project_id = safe_project_id(project_id)
    project = next((p for p in read_db() if p.get("id") == project_id), None)
    if not project:
        raise HTTPException(404, "Project not found")
    blocks, cursor = [], 0.0
    for index, scene in enumerate(project.get("scenes") or [], 1):
        duration = max(1, min(600, float(scene.get("duration") or 8)))
        text = str(scene.get("narration") or scene.get("description") or scene.get("title") or "").strip()
        if text:
            blocks.append(f"{index}\n{srt_time(cursor)} --> {srt_time(cursor + duration)}\n{text}")
        cursor += duration
    return "\n\n".join(blocks) + ("\n" if blocks else "")

@app.post("/api/export/{project_id}/prompt-pack")
def export_prompt_pack(project_id: str):
    project_id = safe_project_id(project_id)
    project = next((p for p in read_db() if p.get("id") == project_id), None)
    if not project:
        raise HTTPException(404, "Project not found")
    lines = [f"# {project.get('title', 'Shivaay Story')} — Prompt Pack", "", "## Character continuity bible", ""]
    for char in project.get("characters", []):
        lines += [f"### {char.get('name', 'Character')}", f"- Role: {char.get('role', '')}", f"- Age: {char.get('age', '')}", f"- Appearance: {char.get('appearance', '')}", f"- Outfit: {char.get('outfit', '')}", f"- Voice: {char.get('voice', '')}", f"- Continuity: {char.get('continuity', '')}", ""]
    lines += ["## Scene prompts", ""]
    for i, scene in enumerate(project.get("scenes", []), 1):
        lines += [f"### Scene {i}: {scene.get('title', '')}", f"Duration: {scene.get('duration', 8)} seconds", "", "**Action / narration**", str(scene.get("description", "")), "", "**Visual prompt**", str(scene.get("prompt", "")), "", "**Negative prompt**", str(scene.get("negative", "")), ""]
    return {"filename": f"{project_id}-prompt-pack.md", "markdown": "\n".join(lines)}
