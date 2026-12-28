from functools import lru_cache
import subprocess

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from bailian import paths
from render import FILE, ROOT, render

router = APIRouter()


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
@lru_cache(maxsize=1)
def reader():
    path = ROOT.parent / FILE
    if path.is_file():
        html = path.read_text(encoding="utf8")
    else:
        try:
            html = subprocess.check_output(
                ["git", "show", "9d65d8a13bb492d4dd1321fc6eb0aa4393c70ceb:" + FILE],
                cwd=ROOT, timeout=5
            ).decode()
        except (OSError, subprocess.SubprocessError) as exc:
            raise HTTPException(503, "Fetch origin codex/desktop-reader first") from exc
    try:
        return render(html)
    except ValueError as exc:
        raise HTTPException(503, str(exc)) from exc


@router.get("/api/v1/animation/poster")
def poster():
    return FileResponse(ROOT / "campus.png", media_type="image/png")


@router.get("/api/v1/animation/campus")
def campus():
    video = playback_file()
    if not video.is_file():
        raise HTTPException(404, "Video not generated")
    return FileResponse(video, media_type="video/mp4")


@router.get("/api/v1/animation/available")
def available():
    return {"ready": playback_file().is_file()}


def playback_file():
    video = paths()[2]
    return video if video.is_file() else ROOT / "campus-demo.mp4"
