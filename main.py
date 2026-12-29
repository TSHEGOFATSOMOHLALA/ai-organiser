import os
import sqlite3
from contextlib import contextmanager
from datetime import date

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

import ai

load_dotenv()
app = FastAPI(title="AI Organiser")


@contextmanager
def db():
    con = sqlite3.connect(os.getenv("DB_PATH", "organiser.db"))
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS actions (
        id INTEGER PRIMARY KEY, task TEXT, owner TEXT, due TEXT, priority TEXT,
        project TEXT, evidence TEXT, verified INTEGER, done INTEGER DEFAULT 0)""")
    try:
        with con:
            yield con
    finally:
        con.close()


class Notes(BaseModel):
    text: str = Field(min_length=5, max_length=12000)


class Status(BaseModel):
    done: bool


def score(a: dict) -> int:
    """What matters most: overdue and due soon first, then priority."""
    points = {"high": 30, "medium": 20, "low": 10}[a["priority"]]
    if a["due"]:
        days = (date.fromisoformat(a["due"]) - date.today()).days
        points += 50 if days < 0 else 40 if days == 0 else max(0, 30 - days * 3)
    return points


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.post("/api/notes")
def add_notes(notes: Notes):
    try:
        result = ai.analyse(notes.text)
    except RuntimeError as e:
        raise HTTPException(500, str(e))
    except (httpx.HTTPError, ValueError, KeyError, AttributeError):
        raise HTTPException(502, "The AI did not give a usable answer. Please try again.")
    with db() as con:
        seen = {r["task"].strip().lower() for r in con.execute("SELECT task FROM actions WHERE done = 0")}
        result["skipped"] = 0
        for a in result["actions"]:
            key = a["task"].strip().lower()
            if key in seen:
                result["skipped"] += 1
                continue
            seen.add(key)
            con.execute(
                "INSERT INTO actions (task, owner, due, priority, project, evidence, verified) "
                "VALUES (:task, :owner, :due, :priority, :project, :evidence, :verified)", a)
    return result


@app.get("/api/actions")
def list_actions():
    with db() as con:
        rows = [dict(r) for r in con.execute("SELECT * FROM actions")]
    return sorted(rows, key=lambda a: (a["done"], -score(a)))


@app.patch("/api/actions/{action_id}")
def set_status(action_id: int, status: Status):
    with db() as con:
        cur = con.execute("UPDATE actions SET done = ? WHERE id = ?", (status.done, action_id))
    if not cur.rowcount:
        raise HTTPException(404, "Not found")
    return {"ok": True}


@app.delete("/api/actions/{action_id}")
def delete_action(action_id: int):
    with db() as con:
        cur = con.execute("DELETE FROM actions WHERE id = ?", (action_id,))
    if not cur.rowcount:
        raise HTTPException(404, "Not found")
    return {"ok": True}
