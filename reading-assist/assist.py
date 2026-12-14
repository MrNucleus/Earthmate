import json
from pathlib import Path

DATA = json.loads(Path(__file__).with_name("sample.json").read_text(encoding="utf8"))


GUIDES = json.loads(Path(__file__).with_name("paragraphs.json").read_text(encoding="utf-8-sig"))


def explain(pid, text, language):
    row = DATA.get(pid)
    if not row or not text.strip() or text.strip() not in row["text"]:
        raise ValueError("Selection must occur in the specified paragraph")
    refs = [pid, "P02"] if pid == "P04" else [pid]
    answers = GUIDES[pid] if text.strip() == row["text"] else row["answers"]
    return {
        "source": "mock",
        "result": {"explanation": answers["zh"], "translation": answers[language]},
        "evidence": [{"paragraphId": key, "quote": DATA[key]["text"]} for key in refs],
    }
