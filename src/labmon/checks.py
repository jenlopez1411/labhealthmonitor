"""Health check functions.

Each check returns a CheckResult so the rest of the app (database, alerts,
reports) can treat every check the same way.
"""
import platform
import socket
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone

import psutil


@dataclass
class CheckResult:
    host: str       # friendly name, e.g. "lab-server-01"
    check: str      # which check ran, e.g. "disk"
    ok: bool        # True = healthy, False = problem
    value: str      # human-readable detail, e.g. "42.0%"
    timestamp: str  # when it ran (UTC, ISO format)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def check_ping(host: str, address: str, timeout: int = 2) -> CheckResult:
    """Send one ping. The timeout flag differs by OS:
    macOS uses milliseconds, Linux uses seconds."""
    if platform.system() == "Darwin":
        cmd = ["ping", "-c", "1", "-W", str(timeout * 1000), address]
    else:
        cmd = ["ping", "-c", "1", "-W", str(timeout), address]
    try:
        result = subprocess.run(cmd, capture_output=True, timeout=timeout + 3)
        ok = result.returncode == 0  # 0 means the host replied
    except (subprocess.TimeoutExpired, FileNotFoundError):
        ok = False
    return CheckResult(host, "ping", ok, "reachable" if ok else "unreachable", now_iso())


def check_disk(host: str, max_percent: float, path: str = "/") -> CheckResult:
    """Fail if disk usage is above the threshold."""
    percent = psutil.disk_usage(path).percent
    return CheckResult(host, "disk", percent <= max_percent, f"{percent:.1f}%", now_iso())


def check_cpu(host: str, max_percent: float) -> CheckResult:
    """Fail if CPU usage (sampled over 1 second) is above the threshold."""
    percent = psutil.cpu_percent(interval=1)
    return CheckResult(host, "cpu", percent <= max_percent, f"{percent:.1f}%", now_iso())


def check_memory(host: str, max_percent: float) -> CheckResult:
    """Fail if memory usage is above the threshold."""
    percent = psutil.virtual_memory().percent
    return CheckResult(host, "memory", percent <= max_percent, f"{percent:.1f}%", now_iso())


def check_port(host: str, address: str, port: int, timeout: int = 2) -> CheckResult:
    """Try a TCP connection, e.g. to a license server port.
    If it connects, something is listening and the check passes."""
    try:
        with socket.create_connection((address, port), timeout=timeout):
            ok = True
    except OSError:  # refused, timed out, unreachable, etc.
        ok = False
    return CheckResult(host, f"port:{port}", ok, "open" if ok else "closed", now_iso())