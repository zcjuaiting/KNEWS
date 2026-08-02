import os
import sqlite3
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
DB_PATH = os.path.join(INSTANCE_DIR, "analytics.db")


def _now_iso():
    return datetime.now(timezone.utc).isoformat()


def _connect():
    os.makedirs(INSTANCE_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = _connect()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS searches (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                query          TEXT NOT NULL,
                result_count   INTEGER NOT NULL DEFAULT 0,
                execution_time REAL NOT NULL DEFAULT 0,
                created_at     TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS clicks (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                query       TEXT NOT NULL,
                article_url TEXT NOT NULL,
                headline    TEXT NOT NULL,
                created_at  TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_searches_created
                ON searches (created_at);

            CREATE INDEX IF NOT EXISTS idx_clicks_created
                ON clicks (created_at);
            """
        )
        conn.commit()
    finally:
        conn.close()


def record_search(query, result_count, execution_time):
    conn = _connect()
    try:
        conn.execute(
            "INSERT INTO searches (query, result_count, execution_time, created_at) "
            "VALUES (?, ?, ?, ?)",
            (query, result_count, execution_time, _now_iso()),
        )
        conn.commit()
    finally:
        conn.close()


def record_click(query, article_url, headline):
    conn = _connect()
    try:
        conn.execute(
            "INSERT INTO clicks (query, article_url, headline, created_at) "
            "VALUES (?, ?, ?, ?)",
            (query, article_url, headline, _now_iso()),
        )
        conn.commit()
    finally:
        conn.close()


def get_total_searches():
    conn = _connect()
    try:
        row = conn.execute("SELECT COUNT(*) AS n FROM searches").fetchone()
        return row["n"] if row else 0
    finally:
        conn.close()


def get_average_search_time():
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT AVG(execution_time) AS avg_time FROM searches"
        ).fetchone()
        return round(row["avg_time"], 4) if row and row["avg_time"] is not None else 0.0
    finally:
        conn.close()


def get_zero_result_searches():
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS n FROM searches WHERE result_count = 0"
        ).fetchone()
        return row["n"] if row else 0
    finally:
        conn.close()


def get_most_searched_queries(limit=10):
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT query, COUNT(*) AS count "
            "FROM searches "
            "GROUP BY query "
            "ORDER BY count DESC, query ASC "
            "LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_recent_searches(limit=10):
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT query, result_count, execution_time, created_at "
            "FROM searches "
            "ORDER BY id DESC "
            "LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_top_clicked_results(limit=10):
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT headline, article_url, COUNT(*) AS count "
            "FROM clicks "
            "GROUP BY article_url "
            "ORDER BY count DESC, headline ASC "
            "LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_analytics_summary():
    return {
        "total_searches": get_total_searches(),
        "average_search_time": get_average_search_time(),
        "zero_result_searches": get_zero_result_searches(),
        "most_searched": get_most_searched_queries(),
        "recent_searches": get_recent_searches(),
        "top_clicked": get_top_clicked_results(),
    }