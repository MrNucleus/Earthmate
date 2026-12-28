from fastapi import FastAPI, HTTPException

from provider import configured, model_config
from reader import router
from service import Selection, answer


app = FastAPI(title='EarthMate Reading Assist')
app.include_router(router)


@app.get("/health")
def health():
    return {"status": "ok", "mode": "ai" if configured() else "mock"}


@app.post("/api/v1/reading/assist")
def assist(selection: Selection):
    try:
        return answer(selection, model_config())
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
