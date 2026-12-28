from http.client import HTTPException as HTTPError
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from assist import explain
from provider import generate


class Selection(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    courseId: Literal["microeconomics"]
    chapterId: Literal["opportunity-cost"]
    paragraphId: str
    selectedText: str = Field(min_length=1, max_length=500)
    language: Literal["zh", "en", "id", "vi"]
    edition: Literal["base", "in", "id", "th"] = "base"
    task: Literal["explain", "check"]
    studentInput: str = Field(default="", max_length=500)


def answer(selection: Selection, config):
    if (selection.task == "check") != bool(selection.studentInput):
        raise ValueError("Provide studentInput only for check tasks")
    sample = explain(selection.paragraphId, selection.selectedText, selection.language)
    if config:
        try:
            return generate(selection, config)
        except (OSError, HTTPError, ValueError, KeyError, TypeError, IndexError):
            sample["fallback"] = "model_unavailable_or_invalid_response"
    if selection.task == "check":
        sample["evaluated"] = False
    return sample
