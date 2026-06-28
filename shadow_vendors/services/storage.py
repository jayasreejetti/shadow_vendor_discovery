"""
SQLite-backed storage for discovery run results and analyst decisions.

Mirrors the SQLite pattern already used in your monthly scraper job
management layer -- same lightweight approach, swappable for Postgres
later without changing the calling code in routers.py.
"""

from __future__ import annotations
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from shadow_vendors.models.schemas import DiscoveryRunResult, AnalystActionRequest, AnalystActionRecord

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "shadow_vendors.db"


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS discovery_runs (
                run_id TEXT PRIMARY KEY,
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS analyst_actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL,
                domain TEXT NOT NULL,
                action TEXT NOT NULL,
                note TEXT,
                actor TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def save_run(result: DiscoveryRunResult) -> None:
    with get_conn() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO discovery_runs (run_id, result_json, created_at) VALUES (?, ?, ?)",
            (result.summary.run_id, result.model_dump_json(), datetime.now(timezone.utc).isoformat()),
        )


def get_run(run_id: str) -> DiscoveryRunResult | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT result_json FROM discovery_runs WHERE run_id = ?", (run_id,)
        ).fetchone()
    if row is None:
        return None
    return DiscoveryRunResult.model_validate_json(row["result_json"])


def list_runs() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT run_id, created_at FROM discovery_runs ORDER BY created_at DESC"
        ).fetchall()
    return [dict(r) for r in rows]


def record_analyst_action(run_id: str, request: AnalystActionRequest) -> AnalystActionRecord:
    created_at = datetime.now(timezone.utc)
    with get_conn() as conn:
        cursor = conn.execute(
            """
            INSERT INTO analyst_actions (run_id, domain, action, note, actor, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (run_id, request.domain, request.action, request.note, request.actor, created_at.isoformat()),
        )
        action_id = cursor.lastrowid

    # Reflect the action back onto the stored run, so a re-fetch of the
    # run shows the analyst's decision against that vendor.
    run = get_run(run_id)
    if run:
        for v in run.shadow_vendors:
            if v.domain == request.domain:
                v.analyst_action = request.action
        save_run(run)

    return AnalystActionRecord(
        id=action_id,
        run_id=run_id,
        domain=request.domain,
        action=request.action,
        note=request.note,
        actor=request.actor,
        created_at=created_at,
    )


def list_actions_for_run(run_id: str) -> list[AnalystActionRecord]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM analyst_actions WHERE run_id = ? ORDER BY created_at ASC", (run_id,)
        ).fetchall()
    return [
        AnalystActionRecord(
            id=r["id"], run_id=r["run_id"], domain=r["domain"], action=r["action"],
            note=r["note"], actor=r["actor"], created_at=datetime.fromisoformat(r["created_at"]),
        )
        for r in rows
    ]
