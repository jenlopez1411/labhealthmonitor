"""Health check functions. Each returns a CheckResult."""
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass
class CheckResult:
    host: str
    check: str
    ok: bool
    value: str
    timestamp: str


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


# TODO (Step 3): implement these
# def check_ping(host, address) -> CheckResult: ...
# def check_disk(host, max_percent) -> CheckResult: ...
# def check_cpu(host, max_percent) -> CheckResult: ...
# def check_memory(host, max_percent) -> CheckResult: ...
# def check_port(host, address, port) -> CheckResult: ...
