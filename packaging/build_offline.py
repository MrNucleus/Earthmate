"""Export the same lesson as a single offline HTML demo without a model connection."""
import base64
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "reading-assist"))
from assist import DATA
from render import FILE, ROOT, render


def build_demo(folder):
    html = render((root / FILE).read_text(encoding="utf8"))
    start = html.index("function readMode()")
    end = html.index("function attachAssist(item)", start)
    data = json.dumps(DATA).replace("</", "<\\/")
    local = """
async function readMode(){ return {mode:'demo'}; }
async function requestAssist({paragraphId:id,selectedText,language}){
  const row=offlineData[id];
  const guide=selectedText===row.text?paragraphGuides[id]:row.answers;
  return {source:'mock',result:{explanation:guide.zh,translation:guide[language]},
    evidence:(id==='P04'?[id,'P02']:[id]).map(k=>({paragraphId:k,quote:offlineData[k].text}))};
}
"""
    html = html[:start] + "const offlineData=" + data + ";\n" + local + html[end:]
    html = html.replace("  box.append(action);", "  if(!whole){action.textContent='查看教材示例';box.append(action);}")
    html = html.replace("  const result = document.createElement('div');",
                        "  form.querySelector('button').textContent='对照示例';\n  const result = document.createElement('div');", 1)
    html = html.replace("<title>EarthMate V2 · 校园全景与沉浸阅读</title>",
                        "<title>地球同桌 · 小桌学习室 · 离线演示</title>")
    html = html.replace("<head>", """<head>
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:;
media-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<script>if (!location.hash) location.replace('#read/econ');</script>""")
    for alias, filename, mime in (("campus", "campus-demo.webm", "video/webm"),
                                  ("poster", "campus.png", "image/png")):
        media = base64.b64encode((ROOT / filename).read_bytes()).decode("ascii")
        html = html.replace("/api/v1/animation/" + alias, f"data:{mime};base64,{media}")
    if "fetch(" in html or "/api/v1/" in html:
        raise ValueError("Unexpected network dependency in offline demo")
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / "EarthMate-Demo.html"
    path.write_text(html, encoding="utf8")
    return path


if __name__ == "__main__":
    print(build_demo(root / "dist/EarthMate"))
