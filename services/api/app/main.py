"""FastAPI entrypoint for TLU SmartBook Studio v2.0."""
from __future__ import annotations

from contextlib import asynccontextmanager
import mimetypes
from pathlib import Path

import jwt
mimetypes.add_type("text/javascript", ".mjs")
mimetypes.add_type("application/javascript", ".js")

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .config import ROOT_DIR, settings
from .database import SessionLocal, init_db
from .media_guard import PUBLIC_IMAGE_PREFIXES, authorize_storage_request
from .routers import admin, auth, avatar, books, classroom, factory, hotspots, lab, learning, studio, system, teaching


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings.storage_path.mkdir(parents=True, exist_ok=True)
    for sub in ["originals", "pdf", "images", "models", "videos", "previews", "assets", "figure_models", "audio", "avatars", "voices", "packages", "exports"]:
        (settings.storage_path / sub).mkdir(parents=True, exist_ok=True)
    init_db()
    yield


app = FastAPI(
    title="TLU SmartBook Studio API",
    description="Intelligent Interactive Textbook and Virtual Learning Platform API",
    version="3.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:4173", "http://127.0.0.1:4173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Storage media routes: ZERO-TRUST guarded by storage_access_guard_middleware (preserves Range 206 streaming).
@app.middleware("http")
async def storage_access_guard_middleware(request: Request, call_next):
    if request.url.path.startswith("/storage/"):
        db = SessionLocal()
        try:
            authorize_storage_request(request, db)
        except HTTPException as exc:
            return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
        finally:
            db.close()
    response = await call_next(request)
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    if request.url.path.startswith("/storage/") or request.url.path.startswith("/api/v1/"):
        response.headers["Cache-Control"] = "private, no-store"
    return response


for guarded_sub in ["models", "videos", "assets", "figure_models", "avatars", "avatar_cache", "previews"]:
    sub_dir = settings.storage_path / guarded_sub
    sub_dir.mkdir(parents=True, exist_ok=True)
    app.mount(f"/storage/{guarded_sub}", StaticFiles(directory=str(sub_dir)), name=f"storage_{guarded_sub}")

IMAGES_DIR = (settings.storage_path / "images").resolve()
IMAGES_DIR.mkdir(parents=True, exist_ok=True)


@app.get("/storage/images/{file_path:path}", include_in_schema=False)
def serve_storage_image(
    file_path: str,
    request: Request,
    access_token: str | None = Query(default=None),
):
    """Covers/logo are public; extracted textbook figures require valid login + book access (verified by middleware)."""
    target = (IMAGES_DIR / file_path).resolve()
    if not target.is_relative_to(IMAGES_DIR) or not target.is_file():
        raise HTTPException(status_code=404, detail="Không tìm thấy hình ảnh.")
    if not target.name.lower().startswith(PUBLIC_IMAGE_PREFIXES):
        token = access_token
        auth_header = request.headers.get("authorization", "")
        if not token and auth_header.lower().startswith("bearer "):
            token = auth_header[7:].strip()
        if not token:
            raise HTTPException(status_code=401, detail="Hình ảnh giáo trình yêu cầu đăng nhập.")
        try:
            jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        except jwt.PyJWTError as exc:
            raise HTTPException(status_code=401, detail="Phiên đăng nhập không hợp lệ.") from exc
    return FileResponse(str(target))

app.include_router(auth.router, prefix="/api/v1")
app.include_router(system.router, prefix="/api/v1")
app.include_router(books.router, prefix="/api/v1")
app.include_router(hotspots.router, prefix="/api/v1")
app.include_router(studio.router, prefix="/api/v1")
app.include_router(learning.router, prefix="/api/v1")
app.include_router(lab.router, prefix="/api/v1")
app.include_router(factory.router, prefix="/api/v1")
app.include_router(teaching.router, prefix="/api/v1")
app.include_router(classroom.router, prefix="/api/v1")
app.include_router(avatar.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")

# Ensure new V3 tables & safe column migrations exist even when TestClient skips lifespan
init_db()


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "TLU SmartBook Studio API", "version": "3.2.0"}


# Optional production Single Page App serving when `apps/web/dist` is built
WEB_DIST = (ROOT_DIR / "apps" / "web" / "dist").resolve()
if WEB_DIST.exists() and (WEB_DIST / "index.html").exists():
    assets_dir = WEB_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="web_assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        if full_path.startswith(("api/", "storage/")):
            raise HTTPException(status_code=404, detail="Not found")
        candidate = (WEB_DIST / full_path).resolve()
        if full_path and candidate.is_file() and candidate.is_relative_to(WEB_DIST):
            mt = "text/javascript" if candidate.suffix == ".mjs" else None
            return FileResponse(str(candidate), media_type=mt)
        return FileResponse(str(WEB_DIST / "index.html"))
