from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pathlib import Path
from typing import Any
import json, uuid, shutil, mimetypes

ROOT = Path(__file__).parent
DATA = ROOT / "data"
UPLOADS = ROOT / "uploads"
DATA.mkdir(exist_ok=True)
UPLOADS.mkdir(exist_ok=True)
DB = DATA / "projects.json"

def read_db():
    if not DB.exists():
        DB.write_text("[]", encoding="utf-8")
    try:
        return json.loads(DB.read_text(encoding="utf-8"))
    except Exception:
        return []

def write_db(items):
    DB.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

app = FastAPI(title="Shivaay Automation Local API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
def health():
    return {"ok": True, "app": "Shivaay Automation", "storage": "local"}

@app.get("/api/projects")
def list_projects():
    return read_db()

@app.post("/api/projects")
def save_project(project: dict[str, Any]):
    items = read_db()
    if not project.get("id"):
        project["id"] = str(uuid.uuid4())
    for i, old in enumerate(items):
        if old.get("id") == project["id"]:
            items[i] = project
            write_db(items)
            return project
    items.insert(0, project)
    write_db(items)
    return project

@app.delete("/api/projects/{project_id}")
def delete_project(project_id: str):
    items = read_db()
    filtered = [p for p in items if p.get("id") != project_id]
    if len(filtered) == len(items):
        raise HTTPException(404, "Project not found")
    write_db(filtered)
    return {"deleted": project_id}

@app.post("/api/assets")
async def upload_asset(file: UploadFile = File(...), project_id: str = "general"):
    safe_name = Path(file.filename or "asset.bin").name.replace(" ", "_")
    asset_id = uuid.uuid4().hex
    folder = UPLOADS / Path(project_id).name
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"{asset_id}_{safe_name}"
    with target.open("wb") as out:
        shutil.copyfileobj(file.file, out)
    return {
        "id": asset_id, "name": safe_name, "size": target.stat().st_size,
        "type": file.content_type or mimetypes.guess_type(safe_name)[0] or "application/octet-stream",
        "url": f"/api/assets/{Path(project_id).name}/{target.name}"
    }

@app.get("/api/assets/{project_id}")
def list_assets(project_id: str):
    folder = UPLOADS / Path(project_id).name
    if not folder.exists():
        return []
    return [{"name": p.name, "size": p.stat().st_size,
             "url": f"/api/assets/{Path(project_id).name}/{p.name}"} for p in folder.iterdir() if p.is_file()]

@app.get("/api/assets/{project_id}/{filename}")
def get_asset(project_id: str, filename: str):
    target = UPLOADS / Path(project_id).name / Path(filename).name
    if not target.exists() or not target.is_file():
        raise HTTPException(404, "Asset not found")
    return FileResponse(target)

@app.delete("/api/assets/{project_id}/{filename}")
def delete_asset(project_id: str, filename: str):
    target = UPLOADS / Path(project_id).name / Path(filename).name
    if not target.exists():
        raise HTTPException(404, "Asset not found")
    target.unlink()
    return {"deleted": filename}
