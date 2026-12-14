import json
from assist import GUIDES
from functools import lru_cache
from pathlib import Path
import subprocess

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from bailian import paths

router = APIRouter()
ROOT = Path(__file__).resolve().parent
FILE = "desktop-reader/EarthMate-V2-Immersive.html"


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
    hook = "  $('draft').value=draft;"
    if html.count(hook) != 1 or html.count("function renderMate(){") != 1:
        raise HTTPException(503, "Incompatible V2 reader")
    html = html.replace("pending={id,text,start:p.textContent.indexOf(text)", "pending={id,text,scope:'paragraph',start:p.textContent.indexOf(text)")
    html = html.replace("selected={...pending,expanded:false", "selected={...pending,expanded:pending.scope==='paragraph'||pending.text.trim()===paragraphs[pending.id][0].trim()")
    html = html.replace("function languageHeader(){", "function languageHeader(){\n  updateParagraphUI();")
    html = html.replace("function highlight(id,text,start){", """function highlight(id,text,start){
  if (text === paragraphs[id]?.[0]) {
    clearMark();
    $(id).classList.add('noted','whole-reading');
    return;
  }""").replace("function clearMark(){", """function clearMark(){
  document.querySelectorAll('.whole-reading').forEach(el=>el.classList.remove('whole-reading'));""")
    html = html.replace("const text=evidence[id][0];", "const text=course.id==='econ'?paragraphs[id][0]:evidence[id][0];")
    html = html.replace("highlight(id,evidence[id][0]);", "highlight(id,selected?.scope==='paragraph' && selected.id===id ? paragraphs[id][0] : evidence[id][0]);")
    script = "const paragraphGuides=" + json.dumps(GUIDES).replace("</", "<\\/") + ";\n"
    script += (ROOT / "bridge.js").read_text(encoding="utf8")
    html = html.replace('</head>', '<style>' + (ROOT / 'video.css').read_text(encoding="utf8") + '</style></head>')
    html = html.replace("function closeMate(){", "function closeMate(){\n  document.querySelector('#mate video')?.pause();")
    return html.replace("function renderMate(){", script + "\nfunction renderMate(){").replace(
        hook, hook + "\n  attachAssist(selected);")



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
