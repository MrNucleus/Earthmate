from http.client import HTTPException as HTTPError
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from reader import router
from assist import explain
from provider import configured, generate

app = FastAPI(title='EarthMate Reading Assist')
app.include_router(router)


class Selection(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    courseId: Literal["microeconomics"]
    chapterId: Literal["opportunity-cost"]
    paragraphId: str
    selectedText: str = Field(min_length=1, max_length=500)
    language: Literal["zh", "en", "id", "vi"]
    task: Literal["explain", "check"]
    studentInput: str = Field(default="", max_length=500)


@app.get("/health")
def health():
    return {"status": "ok", "mode": "ai" if configured() else "mock"}


@app.post("/api/v1/reading/assist")
def assist(selection: Selection):
    if (selection.task == "check") != bool(selection.studentInput):
        raise HTTPException(422, "Provide studentInput only for check tasks")
    try:
        sample = explain(selection.paragraphId, selection.selectedText, selection.language)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if configured():
        try:
            return generate(selection)
        except (OSError, HTTPError, ValueError, KeyError, TypeError, IndexError):
            sample["fallback"] = "model_unavailable_or_invalid_response"
    if selection.task == "check":
        sample["evaluated"] = False
    return sample
