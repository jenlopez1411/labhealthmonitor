from labmon.checks import CheckResult, now_iso
from labmon.db import get_failures, get_recent, init_db, save_results


def make(ok, check="disk", host="h"):
    return CheckResult(host, check, ok, "42%", now_iso())


def test_save_and_read_back():
    conn = init_db(":memory:")  # temporary in-memory database
    save_results(conn, [make(True), make(False, check="cpu")])
    rows = get_recent(conn)
    assert len(rows) == 2
    assert rows[0].check == "cpu"      # newest first
    assert rows[0].ok is False
    assert rows[1].ok is True


def test_get_failures_only_returns_failed():
    conn = init_db(":memory:")
    save_results(conn, [make(True), make(False), make(True)])
    failures = get_failures(conn)
    assert len(failures) == 1
    assert failures[0].ok is False


def test_limit_is_respected():
    conn = init_db(":memory:")
    save_results(conn, [make(True) for _ in range(5)])
    assert len(get_recent(conn, limit=3)) == 3
