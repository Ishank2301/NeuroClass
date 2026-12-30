"""Read-only validation label counts. No uploads or inference."""
from contextlib import closing
from pathlib import Path
import sqlite3
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parent
DATABASE = (ROOT / "labels.sqlite").as_uri() + "?mode=ro&immutable=1"
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(CORSMiddleware, allow_origins=["https://ishank2301.github.io"], allow_methods=["GET"])


def read(statement, values=()):
    try:
        with closing(sqlite3.connect(DATABASE, uri=True)) as db:
            db.row_factory = sqlite3.Row
            return [dict(row) for row in db.execute(statement, values)]
    except sqlite3.Error:
        raise HTTPException(503, "Label catalog unavailable") from None


@app.get("/api/health")
def health():
    counts = read("SELECT count(*) AS labels, sum(quantity) AS total FROM labels")[0]
    if counts["labels"] != 4 or not counts["total"]:
        raise HTTPException(503, "Incomplete label catalog")
    return {"status": "ok", "database": "sqlite", "inference": False, **counts}


@app.get("/api/labels")
def labels(label: str = Query("", max_length=32), order: Literal["size", "name"] = "size"):
    ordering = "quantity DESC, label" if order == "size" else "label"
    result = read("""SELECT label, quantity FROM labels
                     WHERE ?='' OR label=? COLLATE NOCASE ORDER BY """ + ordering, (label, label))
    return {"total": health()["total"], "labels": result}


app.mount("/", StaticFiles(directory=ROOT / "web", html=True))
