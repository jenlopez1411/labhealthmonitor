import socket
import subprocess
from types import SimpleNamespace

from labmon import checks


def test_check_result_fields():
    r = checks.CheckResult("lab-server-01", "disk", True, "42%", checks.now_iso())
    assert r.ok is True
    assert r.host == "lab-server-01"


# --- disk / cpu / memory: we fake psutil so tests are fast and predictable ---

def test_disk_ok_below_threshold(monkeypatch):
    monkeypatch.setattr(checks.psutil, "disk_usage", lambda p: SimpleNamespace(percent=50.0))
    assert checks.check_disk("h", 90).ok is True


def test_disk_fails_above_threshold(monkeypatch):
    monkeypatch.setattr(checks.psutil, "disk_usage", lambda p: SimpleNamespace(percent=95.0))
    r = checks.check_disk("h", 90)
    assert r.ok is False
    assert r.value == "95.0%"


def test_cpu_fails_above_threshold(monkeypatch):
    monkeypatch.setattr(checks.psutil, "cpu_percent", lambda interval: 99.0)
    assert checks.check_cpu("h", 85).ok is False


def test_memory_ok_below_threshold(monkeypatch):
    monkeypatch.setattr(checks.psutil, "virtual_memory", lambda: SimpleNamespace(percent=40.0))
    assert checks.check_memory("h", 90).ok is True


# --- ping: we fake the ping command's result ---

def test_ping_success(monkeypatch):
    monkeypatch.setattr(checks.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=0))
    assert checks.check_ping("h", "127.0.0.1").ok is True


def test_ping_failure(monkeypatch):
    monkeypatch.setattr(checks.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=1))
    assert checks.check_ping("h", "10.255.255.1").ok is False


def test_ping_timeout_is_handled(monkeypatch):
    def boom(*a, **k):
        raise subprocess.TimeoutExpired(cmd="ping", timeout=1)
    monkeypatch.setattr(checks.subprocess, "run", boom)
    assert checks.check_ping("h", "10.255.255.1").ok is False


# --- port: we open a real temporary server on a free port ---

def test_port_open():
    server = socket.socket()
    server.bind(("127.0.0.1", 0))  # port 0 = let the OS pick a free port
    server.listen(1)
    port = server.getsockname()[1]
    try:
        assert checks.check_port("h", "127.0.0.1", port).ok is True
    finally:
        server.close()


def test_port_closed():
    server = socket.socket()
    server.bind(("127.0.0.1", 0))
    port = server.getsockname()[1]
    server.close()  # nothing is listening now
    assert checks.check_port("h", "127.0.0.1", port).ok is False