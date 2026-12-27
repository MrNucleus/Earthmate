"""Shared V2 reader with selection help and whole-paragraph guides."""
import json
from pathlib import Path

from assist import GUIDES
from curriculum import client_graph

ROOT = Path(__file__).resolve().parent
FILE = "desktop-reader/EarthMate-V2-Immersive.html"


def render(html):
    hook = "  $('draft').value=draft;"
    if html.count(hook) != 1 or html.count("function renderMate(){") != 1:
        raise ValueError("Incompatible V2 reader")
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
    practice = json.loads((ROOT / "practice.json").read_text(encoding="utf8"))
    for key, value in (("studyGraph", client_graph()), ("practiceBank", practice)):
        script += "const " + key + "=" + json.dumps(value).replace("</", "<\\/") + ";\n"
    for file in ("learning-core.js", "language-picker.js", "study.js", "bridge.js"):
        script += (ROOT / file).read_text(encoding="utf8") + "\n"
    script += "$('language').value=language; languagePicker($('language'));\n"
    styles = "\n".join((ROOT / file).read_text(encoding="utf8") for file in ("video.css", "study.css", "language-picker.css"))
    html = html.replace('</head>', '<style>' + styles + '</style></head>')
    html = html.replace("function closeMate(){", "function closeMate(){\n  document.querySelector('#mate video')?.pause();")
    return html.replace("function renderMate(){", script + "\nfunction renderMate(){").replace(
        hook, hook + "\n  attachAssist(selected);")
