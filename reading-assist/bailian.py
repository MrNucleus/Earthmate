import base64
import hashlib
import json
import os
import re
import time
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, build_opener

from provider import NoRedirect

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".animation-cache"
WORKSPACE = os.getenv("BAILIAN_WORKSPACE_ID", "").strip()
if WORKSPACE and not re.fullmatch(r"ws-[a-zA-Z0-9-]+", WORKSPACE):
    raise ValueError("Invalid BAILIAN_WORKSPACE_ID")
BASE = (f"https://{WORKSPACE}.cn-beijing.maas.aliyuncs.com/api/v1"
        if WORKSPACE else "https://dashscope.aliyuncs.com/api/v1")
MODEL = "wan2.6-i2v-flash"
PROMPT = ("二维校园教学动画，保持首帧构图、三条路和建筑位置。背蓝色书包的大学生在岔路口停下，"
          "向左右看，最后沿中间的路走向社团活动中心。树叶轻摆，镜头稳定，单镜头，无文字和数字。")


def payload(frame):
    if not frame.startswith(b"\x89PNG\r\n\x1a\n") or len(frame) > 5_000_000:
        raise ValueError("Invalid PNG")
    return dict(model=MODEL, input=dict(prompt=PROMPT, img_url="data:image/png;base64," +
                base64.b64encode(frame).decode()), parameters=dict(resolution="720P", duration=10, audio=False))


def request(key, task=None, body=None):
    headers = {"Authorization": "Bearer " + key}
    if task is None:
        path = "/services/aigc/video-generation/video-synthesis"
        headers.update({"Content-Type": "application/json", "X-DashScope-Async": "enable"})
    else:
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", task):
            raise ValueError("Invalid task ID")
        path = "/tasks/" + task
    req = Request(BASE + path, json.dumps(body).encode() if body else None, headers)
    with build_opener(NoRedirect()).open(req, timeout=30) as response:
        return json.load(response)["output"]


def download(url, target):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not (parsed.hostname or "").endswith((".aliyuncs.com", ".aliyun.com")):
        raise ValueError("Unexpected video host")
    tmp = target.with_suffix(".part")
    try:
        with build_opener(NoRedirect()).open(url, timeout=60) as response, tmp.open("wb") as file:
            while chunk := response.read(65536):
                if file.tell() + len(chunk) > 100_000_000:
                    raise ValueError("Video too large")
                file.write(chunk)
            if file.tell() != int(response.headers.get("Content-Length", file.tell())):
                raise ValueError("Incomplete download")
        with tmp.open("rb") as file:
            if file.read(12)[4:8] != b"ftyp":
                raise ValueError("Expected MP4")
        tmp.replace(target)
    finally:
        tmp.unlink(missing_ok=True)


def paths():
    body = payload((ROOT / "campus.png").read_bytes())
    name = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    return body, CACHE / (name + ".json"), CACHE / (name + ".mp4")


def save(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data), encoding="utf8")
    tmp.replace(path)


def run(key, confirm=False, polls=120):
    body, record, video = paths()
    if video.exists():
        return "CACHED"
    CACHE.mkdir(exist_ok=True)
    if not record.exists():
        if not confirm:
            return "PREVIEW"
        # Reserve before POST. Never blindly resubmit after an ambiguous timeout.
        with record.open("x", encoding="utf8") as file:
            json.dump({"state": "UNCONFIRMED"}, file)
        task = request(key, body=body)["task_id"]
        print("Task ID:", task, flush=True)
        save(record, {"task": task, "state": "PENDING"})
    state = json.loads(record.read_text(encoding="utf8"))
    if not state.get("task") or state["state"] in ("FAILED", "CANCELED", "UNKNOWN"):
        return state["state"]
    for index in range(polls):
        if index:
            time.sleep(10)
        output = request(key, task=state["task"])
        status = output["task_status"]
        save(record, {"task": state["task"], "state": status})
        print(status, flush=True)
        if status == "SUCCEEDED":
            download(output["video_url"], video)
            return "READY"
        if status not in ("PENDING", "RUNNING"):
            return status
    return "PAUSED"


if __name__ == "__main__":
    import getpass
    import sys
    import warnings
    from urllib.error import HTTPError
    _, record, video = paths()
    print(MODEL, "720P / 10s / silent", ROOT / "campus.png")
    if video.exists():
        print("Cached:", video)
    elif "--run" not in sys.argv:
        print("Preview only. Use --run to submit or resume.")
    else:
        if not sys.stdin.isatty():
            raise SystemExit("Interactive terminal required")
        if not record.exists() and input("Upload campus.png to Bailian (~CNY 1.50). Type YES: ") != "YES":
            raise SystemExit("Cancelled")
        warnings.simplefilter("error", getpass.GetPassWarning)
        key = getpass.getpass("Beijing DashScope key (hidden): ").strip()
        if not key:
            raise SystemExit("Missing key")
        try:
            print(run(key, confirm=True))
        except HTTPError as exc:
            raise SystemExit(f"HTTP {exc.code}. Check console before retrying.") from None
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise SystemExit(f"{type(exc).__name__}. Check task record and console.") from None
