import os
import sqlite3
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.getenv("DATA_DIR", "/app/data"))
DB_PATH = DATA_DIR / "notes.db"

DATA_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Homelab Notes")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def initialize_database():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA journal_mode=WAL")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                content TEXT NOT NULL DEFAULT ''
            )
        """)

        conn.execute("""
            INSERT OR IGNORE INTO notes (id, content)
            VALUES (1, '')
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


initialize_database()


class NotesUpdate(BaseModel):
    content: str = Field(max_length=20000)


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=300)


class TaskUpdate(BaseModel):
    completed: bool


@app.get("/api/state")
def get_state(conn: sqlite3.Connection = Depends(get_db)):
    note = conn.execute(
        "SELECT content FROM notes WHERE id = 1"
    ).fetchone()

    tasks = conn.execute("""
        SELECT id, title, completed, created_at
        FROM tasks
        ORDER BY completed ASC, id DESC
    """).fetchall()

    return {
        "notes": note["content"],
        "tasks": [
            {
                "id": task["id"],
                "title": task["title"],
                "completed": bool(task["completed"]),
                "created_at": task["created_at"]
            }
            for task in tasks
        ]
    }


@app.put("/api/notes")
def update_notes(
    payload: NotesUpdate,
    conn: sqlite3.Connection = Depends(get_db)
):
    conn.execute(
        "UPDATE notes SET content = ? WHERE id = 1",
        (payload.content,)
    )
    conn.commit()
    return {"success": True}


@app.post("/api/tasks", status_code=201)
def create_task(
    payload: TaskCreate,
    conn: sqlite3.Connection = Depends(get_db)
):
    title = payload.title.strip()

    if not title:
        raise HTTPException(status_code=400, detail="Task cannot be empty")

    cursor = conn.execute(
        "INSERT INTO tasks (title) VALUES (?)",
        (title,)
    )
    conn.commit()

    return {"id": cursor.lastrowid, "title": title, "completed": False}


@app.patch("/api/tasks/{task_id}")
def update_task(
    task_id: int,
    payload: TaskUpdate,
    conn: sqlite3.Connection = Depends(get_db)
):
    cursor = conn.execute(
        "UPDATE tasks SET completed = ? WHERE id = ?",
        (int(payload.completed), task_id)
    )
    conn.commit()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")

    return {"success": True}


@app.delete("/api/tasks/{task_id}")
def delete_task(
    task_id: int,
    conn: sqlite3.Connection = Depends(get_db)
):
    cursor = conn.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )
    conn.commit()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")

    return {"success": True}


@app.get("/health")
def health():
    return {"status": "healthy"}


app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.get("/")
def index():
    return FileResponse(BASE_DIR / "static" / "index.html")