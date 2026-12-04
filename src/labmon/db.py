"""SQLite storage for check results."""
import sqlite3
from typing import Iterable, List

from labmon.checks import CheckResult

SCHEMA = """
CREATE TABLE IF NOT EXISTS results (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    host      TEXT NOT NULL,
    check_name TEXT NOT NULL,
    ok        INTEGER NOT NULL,   -- 1 = healthy, 0 = problem
    value     TEXT NOT NULL,
    timestamp TEXT NOT NULL
);
"""


def init_db(path: str = "labmon.db") -> sqlite3.Connection:
    """Open (or create) the database and make sure the table exists.
    Use ':memory:' as the path for a throwaway database in tests."""
    conn = sqlite3.connect(path)
    conn.execute(SCHEMA)
    conn.commit()
    return conn


def save_results(conn: sqlite3.Connection, results: Iterable[CheckResult]) -> None:
    """Insert check results. The ? placeholders keep inputs safe from SQL injection."""
    conn.executemany(
        "INSERT INTO results (host, check_name, ok, value, timestamp) VALUES (?, ?, ?, ?, ?)",
        [(r.host, r.check, int(r.ok), r.value, r.timestamp) for r in results],
    )
    conn.commit()


def get_recent(conn: sqlite3.Connection, limit: int = 20) -> List[CheckResult]:
    """Newest results first."""
    rows = conn.execute(
        "SELECT host, check_name, ok, value, timestamp FROM results ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    return [CheckResult(h, c, bool(ok), v, t) for h, c, ok, v, t in rows]


def get_failures(conn: sqlite3.Connection, limit: int = 20) -> List[CheckResult]:
    """Newest failed results first (useful for the dashboard later)."""
    rows = conn.execute(
        "SELECT host, check_name, ok, value, timestamp FROM results "
        "WHERE ok = 0 ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    return [CheckResult(h, c, bool(ok), v, t) for h, c, ok, v, t in rows]
