import json
import os
import sqlite3
from typing import Optional

from pydantic import BaseModel

from core.state import TutorState

DB_PATH = os.path.join(os.path.dirname(__file__), "sessions.sqlite3")


class SessionRecord(BaseModel):
    id: str
    title: str
    created_at: float
    state: TutorState


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                created_at REAL NOT NULL,
                state_json TEXT NOT NULL
            )
        """)
        conn.commit()


def _serialize_state(state: TutorState) -> str:
    """
    Pydantic v2 / v1 모두 대응
    """
    if hasattr(state, "model_dump_json"):
        return state.model_dump_json()
    return state.json()


def _deserialize_state(state_json: str) -> TutorState:
    """
    JSON 문자열 → TutorState 복원
    """
    data = json.loads(state_json)
    return TutorState(**data)


def save_session(record: SessionRecord):
    state_json = _serialize_state(record.state)

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO sessions (id, title, created_at, state_json)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                title = excluded.title,
                state_json = excluded.state_json
        """, (
            record.id,
            record.title,
            record.created_at,
            state_json,
        ))
        conn.commit()


def get_session(session_id: str) -> Optional[SessionRecord]:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("""
            SELECT id, title, created_at, state_json
            FROM sessions
            WHERE id = ?
        """, (session_id,))
        row = cur.fetchone()

    if not row:
        return None

    try:
        state = _deserialize_state(row[3])
    except Exception as e:
        print(f"[DB] Error loading session state ({session_id}): {e}")
        return None

    return SessionRecord(
        id=row[0],
        title=row[1],
        created_at=row[2],
        state=state,
    )


def list_sessions() -> list[SessionRecord]:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("""
            SELECT id, title, created_at, state_json
            FROM sessions
            ORDER BY created_at DESC
        """)
        rows = cur.fetchall()

    results: list[SessionRecord] = []

    for row in rows:
        try:
            state = _deserialize_state(row[3])
            results.append(
                SessionRecord(
                    id=row[0],
                    title=row[1],
                    created_at=row[2],
                    state=state,
                )
            )
        except Exception as e:
            print(f"[DB] Error loading session {row[0]}: {e}")
            continue

    return results